"""Read VOD manifests and segments from the protected video directory."""

import re
from pathlib import Path

from django.http import Http404
from django.shortcuts import get_object_or_404

from video_app.conversion import HLS_HEIGHTS
from video_app.models import Video, VideoStatus
from video_app.outputs import video_directory

HLS_RESOLUTIONS = frozenset(f"{height}p" for height in HLS_HEIGHTS)
SEGMENT_NAME = re.compile(r"[0-9]{3,}\.ts")


def hls_path(movie_id, resolution, name):
    """Find a regular file owned by the requested ready video and variant."""
    if resolution not in HLS_RESOLUTIONS:
        raise Http404
    video = get_object_or_404(Video, pk=movie_id, status=VideoStatus.READY)
    root = Path(video.video_file.storage.location)
    relative = (video_directory(video) / resolution / name).relative_to(root)
    try:
        path = root.resolve() / relative
        resolved = path.resolve(strict=True)
    except (OSError, RuntimeError) as error:
        raise Http404 from error
    if resolved != path or not resolved.is_file():
        raise Http404
    return resolved


def segment_uri(line):
    """Keep HLS tags and point segment lines at the API's slash-ended route."""
    if not line or line.startswith("#"):
        if "URI=" in line:
            raise Http404
        return line
    if not SEGMENT_NAME.fullmatch(line):
        raise Http404
    return f"{line}/"


def read_playlist(movie_id, resolution):
    """Use the generated manifest without rewriting the files on disk."""
    path = hls_path(movie_id, resolution, "index.m3u8")
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as error:
        raise Http404 from error
    if not lines or lines[0] != "#EXTM3U" or lines[-1] != "#EXT-X-ENDLIST":
        raise Http404
    return "\n".join(segment_uri(line) for line in lines) + "\n"


def open_segment(movie_id, resolution, name):
    """Open a numbered MPEG-TS segment for Django's file response."""
    if not SEGMENT_NAME.fullmatch(name):
        raise Http404
    path = hls_path(movie_id, resolution, name)
    try:
        return path.open("rb")
    except OSError as error:
        raise Http404 from error
