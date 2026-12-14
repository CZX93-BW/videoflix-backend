"""Recover video jobs and clean up deleted videos' files."""

import logging
import shutil
from uuid import UUID

import django_rq
from django.db import transaction
from redis.exceptions import RedisError
from rq import Retry
from rq.job import JobStatus

from video_app.models import Video, VideoStatus
from video_app.outputs import (
    clear_conversion_output,
    thumbnail_path,
    thumbnail_paths,
    video_directory,
)
from video_app.tasks import conversion_job_id, schedule_conversion

FINISHED_JOB_STATES = {
    JobStatus.FINISHED,
    JobStatus.FAILED,
    JobStatus.STOPPED,
    JobStatus.CANCELED,
}
logger = logging.getLogger(__name__)


def can_retry(video):
    """Check that the source is available and a pending job is inactive."""
    if not video.video_file.storage.exists(video.video_file.name):
        return False
    if video.status == VideoStatus.FAILED or video.processing_id is None:
        return True
    queue = django_rq.get_queue("default")
    job = queue.fetch_job(conversion_job_id(video.processing_id))
    return job is None or job.get_status(refresh=False) in FINISHED_JOB_STATES


def reset_conversion(video):
    """Clear the old generation before requesting a fresh one."""
    if video.processing_id is not None:
        clear_conversion_output(video)
    video.processing_id = None
    video.thumbnail = ""
    video.status = VideoStatus.PENDING
    video.save(update_fields=("processing_id", "thumbnail", "status", "updated_at"))


def requeue_conversion(video_id):
    """Requeue a failed or stranded pending video while holding its row lock."""
    candidates = Video.objects.filter(
        pk=video_id, status__in=(VideoStatus.FAILED, VideoStatus.PENDING)
    ).exclude(video_file="")
    try:
        with transaction.atomic():
            video = candidates.select_for_update().first()
            if video is None or not can_retry(video):
                return False
            reset_conversion(video)
            return schedule_conversion(video.pk)
    except (OSError, RedisError):
        logger.exception("Could not retry video %s.", video_id)
        return False


def delete_video_files(video_id, generation=None):
    """Delete the files for a removed video using its canonical storage paths."""
    video_id = int(video_id)
    if Video.objects.filter(pk=video_id).exists():
        return False
    video = Video(pk=video_id, processing_id=UUID(generation) if generation else None)
    root = video_directory(video)
    if root.exists():
        shutil.rmtree(root)
    if generation:
        temporary, _ = thumbnail_paths(video)
        temporary.unlink(missing_ok=True)
    thumbnail_path(video).unlink(missing_ok=True)
    return True


def enqueue_video_cleanup(video_id, generation):
    """Use RQ for cleanup, falling back to local cleanup if Redis is down."""
    try:
        queue = django_rq.get_queue("default", commit_mode="auto")
        queue.enqueue(delete_video_files, video_id, generation, retry=Retry(max=3))
    except RedisError:
        logger.warning(
            "Redis unavailable. Cleaning deleted video %s locally.", video_id
        )
        delete_video_files(video_id, generation)
