"""Choose storage and paths for a video's source and thumbnail."""

from django.core.files.storage import storages


def protected_video_storage():
    """Resolve the private storage alias for the source field."""
    return storages["protected"]


def saved_video_id(instance):
    """Require the database ID before a file can use it in its path."""
    if instance.pk is None:
        raise ValueError("Save the video before attaching its files.")
    return instance.pk


def video_source_path(instance, filename):
    """Ignore the original filename when storing the source."""
    return f"videos/{saved_video_id(instance)}/original.mp4"


def video_thumbnail_path(instance, filename):
    """Name the public JPEG after the video ID."""
    return f"thumbnails/{saved_video_id(instance)}.jpg"
