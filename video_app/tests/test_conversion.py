"""Test conversion output and failure handling at the FFmpeg boundary."""

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.test import SimpleTestCase

from video_app.conversion import ConversionError, convert_video

RUN_FFMPEG = "video_app.conversion.subprocess.run"
PROBE_VIDEO = "video_app.conversion.probe_video"
PLAYLIST = "#EXTM3U\n#EXT-X-PLAYLIST-TYPE:VOD\n#EXTINF:6.0,\n000.ts\n#EXT-X-ENDLIST\n"


class ConversionTests(SimpleTestCase):
    """Check FFmpeg output handling and recovery at the subprocess boundary."""

    def setUp(self):
        """Create a source fixture and stub its FFprobe metadata."""
        path = Path(self.enterContext(TemporaryDirectory()))
        self.source = path / "original.mp4"
        self.source.write_bytes(b"source")
        self.output = path / "work"
        self.metadata = {
            "format": {
                "format_name": "mov,mp4,m4a,3gp,3g2,mj2",
                "duration": "12.5",
                "tags": {"major_brand": "isom"},
            },
            "streams": [{"width": 1920, "height": 1080}],
        }
        self.probe = self.enterContext(patch(PROBE_VIDEO, return_value=self.metadata))

    def fake_ffmpeg(self, command, *, cwd, **_options):
        """Write a synthetic playlist and segment or thumbnail for each call."""
        if command[-1] == "thumbnail.jpg":
            (cwd / "thumbnail.jpg").write_bytes(b"jpeg")
        else:
            (cwd / "index.m3u8").write_text(PLAYLIST, encoding="utf-8")
            (cwd / "000.ts").write_bytes(b"segment")

    def test_creates_three_hls_variants_and_thumbnail(self):
        """Generate the three target resolutions and the JPEG thumbnail."""
        with patch(RUN_FFMPEG, side_effect=self.fake_ffmpeg) as run:
            convert_video(self.source, self.output)

        self.assertEqual(run.call_count, 4)
        self.probe.assert_called_once_with(self.source)
        for height, call in zip((480, 720, 1080), run.call_args_list[:3], strict=True):
            with self.subTest(height=height):
                command = call.args[0]
                self.assertEqual(command[0], "ffmpeg")
                self.assertEqual(call.kwargs["cwd"], self.output / f"{height}p")
                self.assertTrue(call.kwargs["check"])
                self.assertEqual(call.kwargs["timeout"], 240)
                self.assertIn("0:V:0", command)
                self.assertIn("0:a:0?", command)
                self.assertIn(f"scale=-2:{height}:reset_sar=1", command)
                self.assertIn("expr:gte(t,n_forced*6)", command)
                self.assertIn("%03d.ts", command)
                self.assertEqual(command[-1], "index.m3u8")
        thumb_command = run.call_args.args[0]
        self.assertEqual(thumb_command[thumb_command.index("-ss") + 1], "1.250000")
        self.assertEqual(run.call_args.kwargs["timeout"], 30)
        self.assertEqual((self.output / "thumbnail.jpg").read_bytes(), b"jpeg")
        self.assertEqual(self.source.read_bytes(), b"source")

    def test_undersized_source_does_not_run_ffmpeg(self):
        """Reject low-resolution sources before starting an encoder."""
        self.metadata["streams"][0]["height"] = 720
        with patch(RUN_FFMPEG) as run, self.assertRaises(ValidationError):
            convert_video(self.source, self.output)
        run.assert_not_called()
        self.assertFalse(self.output.exists())

    def test_short_sources_keep_enough_frames_for_a_playable_segment(self):
        """Keep enough frames for HLS playback when the source is very short."""
        self.metadata["format"]["duration"] = "0.4"
        with patch(RUN_FFMPEG, side_effect=self.fake_ffmpeg) as run:
            convert_video(self.source, self.output)
        for call in run.call_args_list[:3]:
            command = call.args[0]
            self.assertIn(
                "tpad=stop_mode=clone:stop_duration=1,fps=10",
                command[command.index("-vf") + 1],
            )
            self.assertEqual(command[command.index("-t") + 1], "1")

    def test_existing_output_directory_is_preserved(self):
        """Leave an existing conversion directory untouched."""
        self.output.mkdir()
        existing = self.output / "keep"
        existing.write_bytes(b"existing")
        with patch(RUN_FFMPEG) as run, self.assertRaises(FileExistsError):
            convert_video(self.source, self.output)
        run.assert_not_called()
        self.assertEqual(existing.read_bytes(), b"existing")

    def test_failed_encodes_remove_partial_output_and_limit_error_details(self):
        """Clean up an incomplete encode and bound its reported error output."""

        def fail_second_variant(command, *, cwd, stderr, **_options):
            """Write the first variant and fail during the second encode."""
            self.fake_ffmpeg(command, cwd=cwd)
            if cwd.name == "720p":
                stderr.write(b"!" * 4096 + b"\nFFmpeg error")
                raise subprocess.CalledProcessError(1, command)

        with (
            patch(RUN_FFMPEG, side_effect=fail_second_variant),
            self.assertRaises(ConversionError) as error,
        ):
            convert_video(self.source, self.output)
        self.assertTrue(str(error.exception).endswith("FFmpeg error"))
        self.assertLessEqual(len(str(error.exception)), 2048)
        self.assertFalse(self.output.exists())
        self.assertEqual(self.source.read_bytes(), b"source")

    def test_ffmpeg_timeout_and_missing_executable_remove_work_directory(self):
        """Remove staged files after a timeout or missing FFmpeg executable."""
        for error in (
            subprocess.TimeoutExpired(["ffmpeg"], 240),
            FileNotFoundError("ffmpeg"),
        ):
            with (
                self.subTest(error=error),
                patch(RUN_FFMPEG, side_effect=error),
                self.assertRaises(ConversionError),
            ):
                convert_video(self.source, self.output)
            self.assertFalse(self.output.exists())

    def test_invalid_playlists_and_missing_segments_are_rejected(self):
        """Reject incomplete playlists and absent or invalid segment output."""
        cases = (
            PLAYLIST.replace("000.ts", "../000.ts"),
            PLAYLIST.replace("000.ts", ""),
            PLAYLIST.replace("#EXT-X-ENDLIST", ""),
            PLAYLIST.replace("#EXTINF", '#EXT-X-KEY:URI="other"\n#EXTINF'),
            PLAYLIST.replace("000.ts", "000.ts\n001.ts"),
        )

        def bad_output(command, *, cwd, **_options):
            """Stub FFmpeg with invalid HLS output for the current case."""
            self.fake_ffmpeg(command, cwd=cwd)
            (cwd / "index.m3u8").write_text(playlist, encoding="utf-8")

        for playlist in cases:
            with (
                self.subTest(playlist=playlist),
                patch(RUN_FFMPEG, side_effect=bad_output),
                self.assertRaises(ConversionError),
            ):
                convert_video(self.source, self.output)
            self.assertFalse(self.output.exists())

    def test_thumbnail_falls_back_to_first_frame_when_seek_returns_none(self):
        """Use the first frame if seeking produces no thumbnail."""

        def skip_first_thumbnail(command, *, cwd, **_options):
            """Skip the first thumbnail frame and write the fallback output."""
            if command[-1] != "thumbnail.jpg" or "0.000000" in command:
                self.fake_ffmpeg(command, cwd=cwd)

        with patch(RUN_FFMPEG, side_effect=skip_first_thumbnail) as run:
            convert_video(self.source, self.output)
        self.assertEqual(run.call_count, 5)
        self.assertEqual((self.output / "thumbnail.jpg").read_bytes(), b"jpeg")

    def test_missing_thumbnail_removes_output(self):
        """Discard the conversion when neither thumbnail attempt succeeds."""

        def no_thumbnail(command, *, cwd, **_options):
            """Write HLS output while leaving the thumbnail missing."""
            if command[-1] != "thumbnail.jpg":
                self.fake_ffmpeg(command, cwd=cwd)

        with (
            patch(RUN_FFMPEG, side_effect=no_thumbnail),
            self.assertRaises(ConversionError),
        ):
            convert_video(self.source, self.output)
        self.assertFalse(self.output.exists())
