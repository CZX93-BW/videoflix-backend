"""Queue conversions and advance the processing status of each video."""

import errno
import logging
import shutil
from functools import partial
from pathlib import Path
from uuid import uuid4

import django_rq
from django.db import connections, transaction
from django.db.models.functions import Now
from redis.exceptions import RedisError
from rq import Retry, get_current_job

from video_app.conversion import ConversionError, convert_video
from video_app.models import Video, VideoStatus
from video_app.outputs import (
    clear_conversion_output,
    conversion_directory,
    publish_outputs,
)

CONVERSION_TASK = "video_app.tasks.convert_uploaded_video"
MAX_RETRIES = 3
TEMPORARY_ERRORS = {errno.EAGAIN, errno.EBUSY, errno.EINTR, errno.ETIMEDOUT}
logger = logging.getLogger(__name__)


def schedule_conversion(video_id):
    """Reserve one generation and queue it only after the database commits."""
    generation = uuid4()
    ready_to_queue = Video.objects.filter(
        pk=video_id, status=VideoStatus.PENDING, processing_id=None
    ).exclude(video_file="")
    if not ready_to_queue.update(processing_id=generation, updated_at=Now()):
        return False
    transaction.on_commit(partial(enqueue_conversion, video_id, generation))
    return True


def enqueue_conversion(video_id, generation):
    """Report a Redis enqueue failure separately from an encoding failure."""
    try:
        queue = django_rq.get_queue("default", commit_mode="auto")
        queue.enqueue(
            CONVERSION_TASK,
            video_id,
            str(generation),
            job_id=conversion_job_id(generation),
            on_failure=conversion_failed,
            on_stopped=conversion_failed,
        )
    except RedisError:
        pending = job_video(video_id, generation, VideoStatus.PENDING)
        pending.update(status=VideoStatus.FAILED, updated_at=Now())
        logger.error("Could not enqueue video %s for conversion.", video_id)


def conversion_job_id(generation):
    """Derive the Redis job ID from a video processing generation."""
    return f"video-{generation.hex}"


def job_video(video_id, generation, *statuses):
    """Match only the generation and states this job is allowed to change."""
    return Video.objects.filter(
        pk=video_id, processing_id=generation, status__in=statuses
    ).exclude(video_file="")


def claim_conversion(video_id, generation):
    """Let one worker claim a pending generation."""
    pending = job_video(video_id, generation, VideoStatus.PENDING)
    if pending.update(status=VideoStatus.PROCESSING, updated_at=Now()):
        return job_video(video_id, generation, VideoStatus.PROCESSING).first()
    return None


def publish_conversion(video):
    """Publish files and commit Ready while holding the video row lock."""
    with transaction.atomic():
        active = job_video(video.pk, video.processing_id, VideoStatus.PROCESSING)
        current = active.select_for_update().first()
        if current is None:
            shutil.rmtree(conversion_directory(video), ignore_errors=True)
            return False
        publish_outputs(current)
        current.status = VideoStatus.READY
        current.save(update_fields=("thumbnail", "status", "updated_at"))
    return True


def clear_failed_attempt(video, status):
    """Remove incomplete files and leave failures visible in the admin."""
    if video.status == VideoStatus.PROCESSING:
        try:
            clear_conversion_output(video)
        except OSError:
            logger.exception("Could not clear conversion files for video %s.", video.pk)
            status = VideoStatus.FAILED
    video.status = status
    video.save(update_fields=("status", "updated_at"))
    return status


def finish_failed_attempt(video_id, generation, status):
    """Update an active failed attempt without touching a newer or ready video."""
    with transaction.atomic():
        active = job_video(
            video_id, generation, VideoStatus.PENDING, VideoStatus.PROCESSING
        )
        video = active.select_for_update().first()
        if video is not None:
            return clear_failed_attempt(video, status) == status
    return False


def retry_available(error):
    """Retry temporary operating system errors up to three times."""
    if isinstance(error, ConversionError) and error.__cause__:
        error = error.__cause__
    if not isinstance(error, OSError) or error.errno not in TEMPORARY_ERRORS:
        return False
    job = get_current_job()
    return job is not None and (job.number_of_retries or 0) < MAX_RETRIES


def convert_uploaded_video(video_id, generation):
    """Convert, publish and record the result of a queued video."""
    video = claim_conversion(video_id, generation)
    if video is None:
        return False
    try:
        convert_video(Path(video.video_file.path), conversion_directory(video))
        return publish_conversion(video)
    except Exception as error:
        if retry_available(error) and finish_failed_attempt(
            video_id, generation, VideoStatus.PENDING
        ):
            return Retry(max=MAX_RETRIES)
        finish_failed_attempt(video_id, generation, VideoStatus.FAILED)
        raise


def conversion_failed(job, connection, *exc_info):
    """Handle a stopped job or a failure reported by RQ outside the task."""
    try:
        video_id, generation = job.args
        finish_failed_attempt(video_id, generation, VideoStatus.FAILED)
    finally:
        connections.close_all()
