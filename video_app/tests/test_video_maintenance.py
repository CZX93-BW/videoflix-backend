"""Test retry and deletion through Django Admin and the Redis queue."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import uuid4

import django_rq
from django.conf import settings
from django.contrib.auth.models import Permission
from django.core.files.base import ContentFile
from django.db import connections, transaction
from django.test import TransactionTestCase
from django.urls import reverse
from django_rq.queues import DjangoRQ
from redis.exceptions import ConnectionError as RedisConnectionError
from rq import SimpleWorker
from rq.job import JobStatus

from auth_app.models import User
from core.storage import ProtectedFileStorage
from video_app.maintenance import delete_video_files
from video_app.models import Category, Video, VideoStatus
from video_app.outputs import conversion_directory, thumbnail_paths, video_directory
from video_app.tasks import schedule_conversion


class VideoMaintenanceTests(TransactionTestCase):
    """Verify Admin retries and cleanup of deleted video files."""

    def setUp(self):
        """Prepare the administrator, isolated queue and private test media."""
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(self.settings(MEDIA_ROOT=self.root / "media"))
        self.enterContext(
            patch.object(
                Video._meta.get_field("video_file"),
                "storage",
                ProtectedFileStorage(location=self.root / "private"),
            )
        )
        self.admin = User.objects.create_superuser(
            "admin", "admin@example.test", "training-password"
        )
        self.client.force_login(self.admin)
        self.video = Video.objects.create(
            category=Category.objects.create(name="Drama"),
            title="Night Train",
            description="A drama set on a train.",
        )
        self.video.video_file.save("clip.mp4", ContentFile(b"source"))
        self.queue = DjangoRQ(
            f"maintenance-test-{uuid4().hex}",
            connection=django_rq.get_connection("default"),
            commit_mode="auto",
        )
        self.enterContext(
            patch.dict(
                "django_rq.settings.QUEUES",
                {self.queue.name: settings.RQ_QUEUES["default"]},
            )
        )
        self.enterContext(patch("django_rq.get_queue", return_value=self.queue))
        self.jobs = []
        self.addCleanup(self.clean_queue)

    def clean_queue(self):
        """Remove queue records belonging to the current maintenance test."""
        for job in self.jobs:
            job.delete()
        self.queue.delete(delete_jobs=True)

    def run_worker(self):
        """Drain maintenance jobs using an isolated RQ worker."""
        connections.close_all()
        worker = SimpleWorker([self.queue], connection=self.queue.connection)
        worker.work(burst=True, logging_level="CRITICAL")

    def add_conversion_files(self, status):
        """Create output fixtures for the video's selected state."""
        self.video.processing_id = uuid4()
        self.video.status = status
        self.video.save(update_fields=("processing_id", "status"))
        work = conversion_directory(self.video)
        variant = video_directory(self.video) / "480p"
        temporary, thumbnail = thumbnail_paths(self.video)
        for directory in (work, variant, thumbnail.parent):
            directory.mkdir(parents=True, exist_ok=True)
        for path in (work / "output", variant / "000.ts", temporary, thumbnail):
            path.write_bytes(b"test output")
        return work, variant, temporary, thumbnail

    def request_retry(self):
        """Invoke the selected-video retry action in Admin."""
        return self.client.post(
            reverse("admin:video_app_video_changelist"),
            {
                "action": "retry_conversions",
                "_selected_action": self.video.pk,
                "index": "0",
            },
        )

    def request_delete(self):
        """Submit the Admin confirmation for a single video deletion."""
        url = reverse("admin:video_app_video_delete", args=[self.video.pk])
        return self.client.post(url, {"post": "yes"})

    def test_retry_failed_video_queues_new_generation_and_preserves_source(self):
        """Give a failed video a new processing ID while keeping its source."""
        files = self.add_conversion_files(VideoStatus.FAILED)
        old_id = self.video.processing_id
        response = self.request_retry()
        self.assertEqual(response.status_code, 302)
        self.video.refresh_from_db()
        self.assertNotEqual(self.video.processing_id, old_id)
        self.assertEqual(self.video.status, VideoStatus.PENDING)
        self.assertFalse(any(path.exists() for path in files))
        self.assertEqual(Path(self.video.video_file.path).read_bytes(), b"source")
        self.jobs.extend(self.queue.jobs)
        self.assertEqual(len(self.jobs), 1)
        self.assertEqual(
            self.jobs[0].args, (self.video.pk, str(self.video.processing_id))
        )

    def test_live_pending_job_is_skipped_on_retry_and_ignores_deletion(self):
        """Skip a pending video with an active job and discard work if deleted."""
        self.assertTrue(schedule_conversion(self.video.pk))
        job = self.queue.jobs[0]
        self.jobs.append(job)
        self.assertEqual(self.request_retry().status_code, 302)
        self.assertEqual(self.queue.job_ids, [job.id])
        self.assertEqual(self.request_delete().status_code, 302)
        self.jobs.extend(item for item in self.queue.jobs if item.id != job.id)
        self.assertEqual(len(self.jobs), 2)
        self.run_worker()
        self.assertEqual(job.get_status(refresh=True), JobStatus.FINISHED)
        self.assertFalse(job.return_value(refresh=True))
        self.assertFalse(video_directory(self.video).exists())

    def test_retry_recovers_pending_video_when_its_job_is_missing(self):
        """Requeue a pending video after its original job disappears."""
        self.video.processing_id = uuid4()
        self.video.save(update_fields=("processing_id",))
        old_id = self.video.processing_id
        self.assertEqual(self.request_retry().status_code, 302)
        self.video.refresh_from_db()
        self.assertNotEqual(self.video.processing_id, old_id)
        self.jobs.extend(self.queue.jobs)
        self.assertEqual(len(self.jobs), 1)
        self.assertEqual(
            self.jobs[0].args, (self.video.pk, str(self.video.processing_id))
        )

    def test_retry_requires_change_permission(self):
        """Restrict the conversion retry action to users with change rights."""
        staff = User.objects.create_user(
            "reader", "reader@example.test", "training-password", is_staff=True
        )
        staff.user_permissions.add(Permission.objects.get(codename="view_video"))
        self.client.force_login(staff)
        Video.objects.filter(pk=self.video.pk).update(status=VideoStatus.FAILED)
        self.request_retry()
        self.video.refresh_from_db()
        self.assertEqual(self.video.status, VideoStatus.FAILED)
        self.assertEqual(self.queue.count, 0)

    def test_ready_video_deletion_removes_only_its_files_via_rq(self):
        """Remove the deleted video's output without affecting other videos."""
        files = self.add_conversion_files(VideoStatus.READY)
        source = Path(self.video.video_file.path)
        foreign = source.parent.parent / "999999" / "original.mp4"
        foreign.parent.mkdir()
        foreign.write_bytes(b"other video")
        self.assertEqual(self.request_delete().status_code, 302)
        self.assertFalse(Video.objects.filter(pk=self.video.pk).exists())
        self.assertTrue(source.exists())
        self.assertTrue(all(path.exists() for path in files))
        self.jobs.extend(self.queue.jobs)
        self.assertEqual(len(self.jobs), 1)
        self.run_worker()
        self.assertEqual(self.jobs[0].get_status(refresh=True), JobStatus.FINISHED)
        self.assertFalse(source.exists())
        self.assertFalse(any(path.exists() for path in files))
        self.assertEqual(foreign.read_bytes(), b"other video")
        delete_video_files(*self.jobs[0].args)

    def test_rolled_back_deletion_keeps_files_and_discards_cleanup(self):
        """Keep media and discard queued cleanup if deletion rolls back."""
        files = self.add_conversion_files(VideoStatus.READY)
        with transaction.atomic():
            self.assertEqual(self.request_delete().status_code, 302)
            self.assertEqual(self.queue.count, 0)
            transaction.set_rollback(True)
        self.video.refresh_from_db()
        self.assertTrue(all(path.exists() for path in files))
        self.assertEqual(self.queue.count, 0)

    def test_cleanup_runs_after_commit_even_when_redis_is_unavailable(self):
        """Clean up committed deletions locally when Redis is unavailable."""
        source = Path(self.video.video_file.path)
        with (
            patch.object(self.queue, "enqueue", side_effect=RedisConnectionError),
            self.assertLogs("video_app.maintenance", level="WARNING"),
        ):
            self.assertEqual(self.request_delete().status_code, 302)
        self.assertFalse(source.exists())

    def test_cleanup_skips_a_video_still_in_the_database(self):
        """Keep media when the video record still exists."""
        source = Path(self.video.video_file.path)
        self.assertFalse(delete_video_files(self.video.pk, None))
        self.assertTrue(source.exists())
