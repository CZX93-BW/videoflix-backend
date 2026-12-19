"""Exercise the video job through isolated Redis queues and PostgreSQL."""

import errno
import os
import signal
from pathlib import Path
from tempfile import TemporaryDirectory
from time import sleep
from unittest.mock import patch
from uuid import uuid4

import django_rq
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import connections, transaction
from django.test import TransactionTestCase
from django.urls import reverse
from django_rq.queues import DjangoRQ
from redis.exceptions import ConnectionError as RedisConnectionError
from rq import SimpleWorker
from rq.job import JobStatus

from auth_app.models import User
from core.storage import ProtectedFileStorage
from video_app.conversion import HLS_HEIGHTS, ConversionError
from video_app.models import Category, Video, VideoStatus
from video_app.tasks import convert_uploaded_video, schedule_conversion
from video_app.worker import VideoWorker

CONVERT = "video_app.tasks.convert_video"


class VideoWorkerTests(TransactionTestCase):
    """Check conversion scheduling, publication and failure recovery."""

    def setUp(self):
        """Isolate the conversion queue, storage and pending video fixture."""
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(self.settings(MEDIA_ROOT=self.root / "media"))
        self.enterContext(
            patch.object(
                Video._meta.get_field("video_file"),
                "storage",
                ProtectedFileStorage(location=self.root / "private"),
            )
        )
        self.video = Video.objects.create(
            category=Category.objects.create(name="Drama"),
            title="Night Train",
            description="A drama set on a train.",
        )
        self.video.video_file.save("clip.mp4", ContentFile(b"source"))
        self.queue = DjangoRQ(
            f"video-test-{uuid4().hex}",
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
        """Remove queue data created by the current conversion test."""
        for job in self.jobs:
            job.delete()
        self.queue.delete(delete_jobs=True)

    def run_worker(self, worker_class=VideoWorker):
        """Drain the conversion queue with the selected RQ worker class."""
        connections.close_all()
        worker = worker_class([self.queue], connection=self.queue.connection)
        worker.work(burst=True, logging_level="CRITICAL")

    def enqueue(self):
        """Schedule conversion for the pending fixture and return its job."""
        self.assertTrue(schedule_conversion(self.video.pk))
        job = self.queue.jobs[0]
        self.jobs.append(job)
        return job

    def fake_conversion(self, source, output):
        """Write synthetic HLS variants and a JPEG into the work directory."""
        video = Video.objects.get(pk=int(source.parent.name))
        self.assertEqual(video.status, VideoStatus.PROCESSING)
        self.assertFalse(video.thumbnail)
        for height in HLS_HEIGHTS:
            variant = output / f"{height}p"
            variant.mkdir(parents=True)
            (variant / "index.m3u8").write_text("#EXTM3U\n", encoding="utf-8")
            (variant / "000.ts").write_bytes(b"segment")
        (output / "thumbnail.jpg").write_bytes(b"jpeg")

    def test_only_committed_generation_is_queued_and_published(self):
        """Queue and publish the reserved generation only after commit."""
        with transaction.atomic():
            self.assertTrue(schedule_conversion(self.video.pk))
            self.assertFalse(schedule_conversion(self.video.pk))
            self.assertEqual(self.queue.count, 0)
        job = self.queue.jobs[0]
        self.jobs.append(job)
        self.video.refresh_from_db()
        self.assertEqual(job.args, (self.video.pk, str(self.video.processing_id)))
        with patch(CONVERT, side_effect=self.fake_conversion):
            self.run_worker()
        self.video.refresh_from_db()
        self.assertEqual(job.get_status(refresh=True), JobStatus.FINISHED)
        self.assertEqual(self.video.status, VideoStatus.READY)
        source = Path(self.video.video_file.path)
        self.assertEqual(source.read_bytes(), b"source")
        for height in HLS_HEIGHTS:
            self.assertEqual(
                (source.parent / f"{height}p" / "000.ts").read_bytes(), b"segment"
            )
        self.assertEqual(Path(self.video.thumbnail.path).read_bytes(), b"jpeg")
        self.assertEqual(
            self.video.thumbnail.url, f"/media/thumbnails/{self.video.pk}.jpg"
        )
        self.assertEqual(list(source.parent.glob(".processing-*")), [])

    def test_rollback_discards_generation_and_job(self):
        """Discard the reservation and pending job when the transaction fails."""
        with transaction.atomic():
            self.assertTrue(schedule_conversion(self.video.pk))
            transaction.set_rollback(True)
        self.video.refresh_from_db()
        self.assertIsNone(self.video.processing_id)
        self.assertEqual(self.video.status, VideoStatus.PENDING)
        self.assertEqual(self.queue.count, 0)

    def test_admin_enqueues_new_sources_and_existing_pending_sources(self):
        """Schedule newly uploaded sources and existing unscheduled videos."""
        admin = User.objects.create_superuser(
            "admin", "admin@example.test", "training-password"
        )
        self.client.force_login(admin)
        data = {
            "category": self.video.category_id,
            "title": self.video.title,
            "description": self.video.description,
        }
        change = reverse("admin:video_app_video_change", args=[self.video.pk])
        self.assertEqual(self.client.post(change, data).status_code, 302)
        self.assertEqual(self.client.post(change, data).status_code, 302)
        add = reverse("admin:video_app_video_add")
        upload = SimpleUploadedFile("clip.mp4", b"second source")
        with patch("video_app.admin.validate_video_upload"):
            self.assertEqual(
                self.client.post(add, {**data, "source": upload}).status_code, 302
            )
        self.jobs.extend(self.queue.jobs)
        self.assertEqual(len(self.jobs), 2)
        self.assertEqual(
            {job.args[0] for job in self.jobs},
            set(Video.objects.values_list("pk", flat=True)),
        )
        with patch(CONVERT, side_effect=self.fake_conversion):
            self.run_worker(SimpleWorker)
        self.assertEqual(Video.objects.filter(status=VideoStatus.READY).count(), 2)

    def test_redis_failure_keeps_the_source_and_marks_video_failed(self):
        """Keep the MP4 available when Redis rejects the conversion job."""
        with patch.object(self.queue, "enqueue", side_effect=RedisConnectionError):
            with self.assertLogs("video_app.tasks", level="ERROR"):
                self.assertTrue(schedule_conversion(self.video.pk))
        self.video.refresh_from_db()
        self.assertEqual(self.video.status, VideoStatus.FAILED)
        self.assertEqual(Path(self.video.video_file.path).read_bytes(), b"source")
        self.assertEqual(self.queue.count, 0)

    def test_old_or_running_generation_does_not_convert_again(self):
        """Skip jobs that belong to a superseded or already claimed attempt."""
        job = self.enqueue()
        with patch(CONVERT) as convert:
            self.assertFalse(convert_uploaded_video(self.video.pk, str(uuid4())))
            Video.objects.filter(pk=self.video.pk).update(status=VideoStatus.PROCESSING)
            self.assertFalse(convert_uploaded_video(*job.args))
        convert.assert_not_called()

    def test_permanent_failure_keeps_the_source_and_removes_partial_output(self):
        """Keep the source and clear staged files when a job fails permanently."""

        def fail(source, output):
            """Create partial output and raise a permanent conversion error."""
            self.fake_conversion(source, output)
            raise ConversionError("Cannot decode the source.")

        job = self.enqueue()
        with patch(CONVERT, side_effect=fail):
            self.run_worker()
        job.refresh()
        self.video.refresh_from_db()
        self.assertEqual(job.get_status(), JobStatus.FAILED)
        self.assertFalse(job.number_of_retries)
        self.assertEqual(self.video.status, VideoStatus.FAILED)
        self.assertFalse(self.video.thumbnail)
        source = Path(self.video.video_file.path)
        self.assertEqual(list(source.parent.iterdir()), [source])

    def test_temporary_failures_are_retried_three_times(self):
        """Bound retries for transient conversion failures to three attempts."""
        job = self.enqueue()
        with patch(CONVERT, side_effect=OSError(errno.EAGAIN, "Try again")):
            self.run_worker(SimpleWorker)
        job.refresh()
        self.video.refresh_from_db()
        self.assertEqual(job.number_of_retries, 3)
        self.assertEqual(job.get_status(), JobStatus.FAILED)
        self.assertEqual(self.video.status, VideoStatus.FAILED)

    def test_failure_during_publication_removes_moved_hls_files(self):
        """Clear already moved files if a later publication step fails."""
        job = self.enqueue()
        with (
            patch(CONVERT, side_effect=self.fake_conversion),
            patch(
                "video_app.outputs.shutil.copyfile", side_effect=OSError("Write error")
            ),
        ):
            self.run_worker(SimpleWorker)
        self.video.refresh_from_db()
        self.assertEqual(job.get_status(refresh=True), JobStatus.FAILED)
        self.assertEqual(self.video.status, VideoStatus.FAILED)
        self.assertFalse(self.video.thumbnail)
        source = Path(self.video.video_file.path)
        self.assertEqual(list(source.parent.iterdir()), [source])

    def test_work_horse_killed_after_claim_is_failed_and_cleaned(self):
        """Record an interrupted worker attempt and remove staged files."""

        def terminate(source, output):
            """Simulate a worker subprocess that exits during conversion."""
            self.fake_conversion(source, output)
            os.kill(os.getpid(), signal.SIGKILL)

        job = self.enqueue()
        with patch(CONVERT, side_effect=terminate):
            self.run_worker()
        self.video.refresh_from_db()
        self.assertEqual(job.get_status(refresh=True), JobStatus.FAILED)
        self.assertEqual(self.video.status, VideoStatus.FAILED)
        source = Path(self.video.video_file.path)
        self.assertEqual(list(source.parent.iterdir()), [source])

    def test_worker_timeout_marks_video_failed_and_clears_work(self):
        """Mark a timed-out conversion failed and clear its work directory."""

        def wait_past_timeout(source, output):
            """Produce temporary output before exceeding the job deadline."""
            self.fake_conversion(source, output)
            sleep(3)

        job = self.enqueue()
        job.timeout = 1
        job.save()
        with patch(CONVERT, side_effect=wait_past_timeout):
            self.run_worker()
        self.video.refresh_from_db()
        self.assertEqual(job.get_status(refresh=True), JobStatus.FAILED)
        self.assertEqual(self.video.status, VideoStatus.FAILED)
        source = Path(self.video.video_file.path)
        self.assertEqual(list(source.parent.iterdir()), [source])

    def test_old_output_is_discarded_if_generation_changes_during_conversion(self):
        """Discard output that belongs to a superseded conversion attempt."""

        def change_generation(source, output):
            """Replace the active processing ID after writing staged output."""
            self.fake_conversion(source, output)
            Video.objects.filter(pk=self.video.pk).update(
                status=VideoStatus.PENDING, processing_id=uuid4()
            )

        job = self.enqueue()
        with patch(CONVERT, side_effect=change_generation):
            self.assertFalse(convert_uploaded_video(*job.args))
        self.video.refresh_from_db()
        self.assertEqual(self.video.status, VideoStatus.PENDING)
        source = Path(self.video.video_file.path)
        self.assertEqual(list(source.parent.iterdir()), [source])
