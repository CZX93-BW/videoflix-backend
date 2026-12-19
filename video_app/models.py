"""Store the categories and metadata of videos in the catalogue."""

from django.db import models

from video_app.storage import (
    protected_video_storage,
    video_source_path,
    video_thumbnail_path,
)


class Category(models.Model):
    """Group videos by genre."""

    name = models.CharField(max_length=100, unique=True)

    class Meta:
        """Prevent empty category names and label the model in Admin."""

        verbose_name_plural = "categories"
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(name=""), name="video_category_name_not_empty"
            )
        ]

    def __str__(self):
        """Return the category name for Admin and related fields."""
        return self.name


class VideoStatus(models.TextChoices):
    """Track processing before a video can appear in the catalogue."""

    PENDING = "pending", "Pending"
    PROCESSING = "processing", "Processing"
    READY = "ready", "Ready"
    FAILED = "failed", "Failed"


class Video(models.Model):
    """Store video metadata and the current processing state."""

    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="videos"
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    video_file = models.FileField(
        upload_to=video_source_path, storage=protected_video_storage, blank=True
    )
    thumbnail = models.FileField(
        upload_to=video_thumbnail_path, blank=True, editable=False
    )
    status = models.CharField(
        max_length=10, choices=VideoStatus, default=VideoStatus.PENDING
    )
    processing_id = models.UUIDField(null=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        """Order recent videos first and enforce valid metadata and status."""

        ordering = ["-created_at", "-pk"]
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(title=""), name="video_title_not_empty"
            ),
            models.CheckConstraint(
                condition=models.Q(status__in=VideoStatus.values),
                name="video_status_valid",
            ),
        ]

    def __str__(self):
        """Return the video title for Admin and related fields."""
        return self.title
