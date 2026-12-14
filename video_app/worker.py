"""Keep video status in sync if RQ loses the conversion subprocess."""

from rq import Worker

from video_app.tasks import CONVERSION_TASK, conversion_failed, logger


class VideoWorker(Worker):
    """Use the standard RQ worker with a hard-stop hook for video jobs."""

    def handle_work_horse_killed(self, job, retpid, ret_val, rusage):
        """Mark the video failed even when the subprocess exits abruptly."""
        super().handle_work_horse_killed(job, retpid, ret_val, rusage)
        if job.func_name == CONVERSION_TASK:
            try:
                conversion_failed(job, self.connection)
            except Exception:
                logger.exception("Could not record interrupted video job %s.", job.id)
