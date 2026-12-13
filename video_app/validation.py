"""Validate the format, duration and resolution of uploaded MP4 sources."""

import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from django.core.exceptions import ValidationError

MAX_UPLOAD_BYTES = 250 * 1024 * 1024
MAX_VIDEO_DURATION = 5 * 60
MIN_VIDEO_HEIGHT = 1080
PROBE_TIMEOUT = 15
PROBE_COMMAND = (
    "ffprobe",
    "-v",
    "error",
    "-protocol_whitelist",
    "file",
    "-f",
    "mov",
    "-select_streams",
    "V:0",
    "-show_entries",
    "stream=width,height:stream_side_data=rotation:stream_tags=rotate:"
    "format=format_name,duration:format_tags=major_brand",
    "-of",
    "json",
)


def probe_video(path):
    """Read selected metadata from a local MP4 without invoking a shell."""
    try:
        result = subprocess.run(
            [*PROBE_COMMAND, str(path)],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            check=True,
            timeout=PROBE_TIMEOUT,
        )
        metadata = json.loads(result.stdout)
        if not isinstance(metadata, dict):
            raise ValueError("Expected an object with video metadata.")
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        raise ValidationError("The MP4 could not be read.", code="probe") from error
    return metadata


def probe_upload(upload):
    """Reuse disk uploads or stage an in-memory upload for FFprobe."""
    if hasattr(upload, "temporary_file_path"):
        return probe_video(upload.temporary_file_path())
    try:
        with TemporaryDirectory() as directory:
            path = Path(directory) / "upload.mp4"
            with path.open("wb") as target:
                for chunk in upload.chunks():
                    target.write(chunk)
            return probe_video(path)
    finally:
        upload.seek(0)


def validate_container(video_format):
    """Distinguish MP4 from common related containers using the file brand."""
    formats = video_format.get("format_name", "").split(",")
    brand = video_format.get("tags", {}).get("major_brand", "").strip().lower()
    if "mp4" not in formats or not brand:
        raise ValidationError("The file must be an MP4 video.", code="container")
    if brand in {"qt", "m4a", "m4b", "mjp2", "mj2s"} or brand.startswith(
        ("3gp", "3g2")
    ):
        raise ValidationError("The file must be an MP4 video.", code="container")


def validate_duration(video_format):
    """Require a positive duration within the local processing limit."""
    try:
        duration = float(video_format.get("duration", 0))
    except (TypeError, ValueError):
        duration = 0
    if not 0 < duration <= MAX_VIDEO_DURATION:
        raise ValidationError(
            "Video must be at most five minutes long.", code="duration"
        )


def display_rotation(stream):
    """Read the video display rotation in quarter turns."""
    side_data = stream.get("side_data_list", [])
    rotation = next(
        (data["rotation"] for data in side_data if "rotation" in data),
        stream.get("tags", {}).get("rotate", 0),
    )
    try:
        degrees = float(rotation) % 360
    except (TypeError, ValueError):
        degrees = None
    if degrees not in {0, 90, 180, 270}:
        raise ValidationError("Unsupported video rotation.", code="resolution")
    return degrees


def validate_resolution(streams):
    """Require a video track with at least 1080 visible pixels of height."""
    if not streams:
        raise ValidationError("The file contains no video track.", code="resolution")
    stream = streams[0]
    width, height = stream.get("width", 0), stream.get("height", 0)
    if display_rotation(stream) in {90, 270}:
        width, height = height, width
    if width <= 0 or height < MIN_VIDEO_HEIGHT:
        raise ValidationError(
            "Video height must be at least 1080 pixels.", code="resolution"
        )


def validate_video_upload(upload):
    """Check the upload before saving it in the private storage."""
    if Path(upload.name).suffix.lower() != ".mp4":
        raise ValidationError("Choose an .mp4 file.", code="extension")
    if upload.size > MAX_UPLOAD_BYTES:
        raise ValidationError("Video file must be at most 250 MiB.", code="size")
    metadata = probe_upload(upload)
    video_format = metadata.get("format", {})
    validate_container(video_format)
    validate_duration(video_format)
    validate_resolution(metadata.get("streams", []))
