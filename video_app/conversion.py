"""Generate VOD variants and a JPEG in a fresh private working directory."""

import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryFile

from video_app.validation import (
    probe_video,
    validate_container,
    validate_duration,
    validate_resolution,
)

HLS_HEIGHTS = (480, 720, 1080)
SEGMENT_SECONDS = "6"
HLS_TIMEOUT = 240
THUMBNAIL_TIMEOUT = 30
ERROR_TAIL_BYTES = 2048
THUMBNAIL_NAME = "thumbnail.jpg"
FFMPEG_INPUT = (
    "ffmpeg",
    "-hide_banner",
    "-loglevel",
    "error",
    "-nostdin",
    "-n",
    "-xerror",
    "-protocol_whitelist",
    "file",
    "-f",
    "mov",
    "-i",
)
HLS_OUTPUT = (
    "-c:v",
    "libx264",
    "-preset",
    "veryfast",
    "-crf",
    "23",
    "-pix_fmt",
    "yuv420p",
    "-flags",
    "+cgop",
    "-force_key_frames",
    f"expr:gte(t,n_forced*{SEGMENT_SECONDS})",
    "-c:a",
    "aac",
    "-ac",
    "2",
    "-b:a",
    "128k",
    "-f",
    "hls",
    "-hls_time",
    SEGMENT_SECONDS,
    "-hls_playlist_type",
    "vod",
    "-hls_segment_type",
    "mpegts",
    "-start_number",
    "0",
    "-hls_segment_filename",
    "%03d.ts",
    "index.m3u8",
)
THUMBNAIL_OUTPUT = (
    "-map",
    "0:V:0",
    "-frames:v",
    "1",
    "-c:v",
    "mjpeg",
    "-pix_fmt",
    "yuvj420p",
    "-q:v",
    "3",
    "-update",
    "1",
    THUMBNAIL_NAME,
)


class ConversionError(Exception):
    """Report an FFmpeg failure or incomplete output."""


def source_duration(source):
    """Recheck the file metadata before encoding and return its duration."""
    metadata = probe_video(source)
    video_format = metadata.get("format", {})
    validate_container(video_format)
    validate_duration(video_format)
    validate_resolution(metadata.get("streams", []))
    return float(video_format["duration"])


def error_tail(error_file):
    """Read a bounded amount of FFmpeg error output."""
    length = error_file.seek(0, 2)
    error_file.seek(max(0, length - ERROR_TAIL_BYTES))
    return error_file.read().decode(errors="replace").strip()


def run_ffmpeg(source, arguments, directory, timeout):
    """Run FFmpeg with a local input and a deadline."""
    command = [*FFMPEG_INPUT, str(source), *arguments]
    with TemporaryFile() as errors:
        try:
            subprocess.run(
                command, cwd=directory, check=True, timeout=timeout, stderr=errors
            )
        except subprocess.CalledProcessError as error:
            raise ConversionError(error_tail(errors) or "FFmpeg failed.") from error
        except subprocess.TimeoutExpired as error:
            raise ConversionError("FFmpeg reached its time limit.") from error
        except OSError as error:
            raise ConversionError("FFmpeg could not be started.") from error


def require_output_file(path):
    """Reject missing and empty output files."""
    if not path.is_file() or path.stat().st_size == 0:
        raise ConversionError(f"FFmpeg did not create a complete {path.name}.")


def validate_playlist(directory):
    """Check that the VOD playlist references only its complete local segments."""
    playlist = directory / "index.m3u8"
    require_output_file(playlist)
    lines = playlist.read_text(encoding="utf-8").splitlines()
    if lines[0] != "#EXTM3U" or lines[-1] != "#EXT-X-ENDLIST":
        raise ConversionError("HLS playlist is incomplete.")
    if "#EXT-X-PLAYLIST-TYPE:VOD" not in lines or any("URI=" in line for line in lines):
        raise ConversionError("HLS playlist must be a self-contained VOD playlist.")
    segments = [line for line in lines if line and not line.startswith("#")]
    if not segments or segments != [f"{i:03d}.ts" for i in range(len(segments))]:
        raise ConversionError("HLS playlist contains unexpected segment paths.")
    for name in segments:
        require_output_file(directory / name)


def hls_video_options(height, duration):
    """Keep clips up to one second long playable as MPEG-TS."""
    scale = f"scale=-2:{height}:reset_sar=1"
    if duration <= 1:
        filters = f"{scale},tpad=stop_mode=clone:stop_duration=1,fps=10"
        return ("-vf", filters, "-t", "1")
    return ("-vf", scale)


def encode_hls(source, directory, height, duration):
    """Encode the first video track and its optional audio as a VOD variant."""
    directory.mkdir()
    arguments = (
        "-map",
        "0:V:0",
        "-map",
        "0:a:0?",
        *hls_video_options(height, duration),
        *HLS_OUTPUT,
    )
    run_ffmpeg(source, arguments, directory, HLS_TIMEOUT)
    validate_playlist(directory)


def encode_thumbnail(source, directory, duration):
    """Capture a frame near the start, using the first frame for short clips."""
    thumbnail = directory / THUMBNAIL_NAME
    arguments = ("-ss", f"{duration / 10:.6f}", *THUMBNAIL_OUTPUT)
    run_ffmpeg(source, arguments, directory, THUMBNAIL_TIMEOUT)
    if not thumbnail.exists():
        arguments = ("-ss", "0.000000", *THUMBNAIL_OUTPUT)
        run_ffmpeg(source, arguments, directory, THUMBNAIL_TIMEOUT)
    require_output_file(thumbnail)


def convert_video(source, output_dir):
    """Populate a new directory, discarding partial output on failure."""
    source = Path(source).resolve(strict=True)
    duration = source_duration(source)
    output_dir = Path(output_dir)
    output_dir.mkdir(mode=0o700)
    try:
        for height in HLS_HEIGHTS:
            encode_hls(source, output_dir / f"{height}p", height, duration)
        encode_thumbnail(source, output_dir, duration)
    except Exception:
        shutil.rmtree(output_dir)
        raise
