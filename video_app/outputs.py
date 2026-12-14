"""Publish converted files and remove partial output for an active generation."""

import shutil
from pathlib import Path

from video_app.conversion import HLS_HEIGHTS, THUMBNAIL_NAME
from video_app.storage import video_thumbnail_path


def video_directory(video):
    """Resolve the private directory assigned to the video ID."""
    return Path(video.video_file.storage.path(f"videos/{video.pk}"))


def conversion_directory(video):
    """Keep unfinished conversion files in a private generation directory."""
    return video_directory(video) / f".processing-{video.processing_id.hex}"


def thumbnail_path(video):
    """Resolve the standard public JPEG path for this video."""
    name = video_thumbnail_path(video, "")
    return Path(video.thumbnail.storage.path(name))


def thumbnail_paths(video):
    """Resolve the final JPEG and its staging path on the same filesystem."""
    final = thumbnail_path(video)
    temporary = final.with_name(f".{video.processing_id.hex}.tmp")
    return temporary, final


def publish_outputs(video):
    """Move checked HLS variants and atomically place the public JPEG."""
    work = conversion_directory(video)
    root = video_directory(video)
    for height in HLS_HEIGHTS:
        variant = f"{height}p"
        (work / variant).rename(root / variant)
    temporary, final = thumbnail_paths(video)
    final.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(work / THUMBNAIL_NAME, temporary)
    temporary.replace(final)
    video.thumbnail = video_thumbnail_path(video, "")
    shutil.rmtree(work)


def clear_conversion_output(video):
    """Remove only outputs, leaving the original MP4 available for retry."""
    root = video_directory(video)
    directories = (conversion_directory(video), *(root / f"{n}p" for n in HLS_HEIGHTS))
    for directory in directories:
        if directory.exists():
            shutil.rmtree(directory)
    for path in thumbnail_paths(video):
        path.unlink(missing_ok=True)
