"""Verify video upload validation and the private source storage."""

import json
from pathlib import Path
from subprocess import CalledProcessError, CompletedProcess, TimeoutExpired
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.files.storage import storages
from django.core.files.uploadedfile import SimpleUploadedFile, TemporaryUploadedFile
from django.test import SimpleTestCase, TestCase

from video_app.models import Category, Video
from video_app.validation import MAX_UPLOAD_BYTES, validate_video_upload

RUN_PROBE = "video_app.validation.subprocess.run"


def metadata(width=1920, height=1080, duration="12.5", brand="isom"):
    """Build FFprobe metadata for configurable video characteristics."""
    return {
        "format": {
            "format_name": "mov,mp4,m4a,3gp,3g2,mj2",
            "duration": duration,
            "tags": {"major_brand": brand},
        },
        "streams": [{"width": width, "height": height}],
    }


def probe_output(data):
    """Encode the supplied metadata as an FFprobe subprocess result."""
    return CompletedProcess(args=[], returncode=0, stdout=json.dumps(data).encode())


class UploadValidationTests(SimpleTestCase):
    """Cover validation rules and the temporary FFprobe input boundary."""

    def assert_rejected(self, upload, code):
        """Check the expected validation error code for an upload."""
        with self.assertRaises(ValidationError) as error:
            validate_video_upload(upload)
        self.assertEqual(error.exception.code, code)

    def test_mp4_uploads_use_private_temporary_files_and_rewind(self):
        """Probe a private temporary copy and rewind the in-memory upload."""
        upload = SimpleUploadedFile("clip.MP4", b"video")

        def run(command, **options):
            """Inspect the temporary file supplied to the FFprobe subprocess."""
            path = Path(command[-1])
            self.assertEqual(path.read_bytes(), b"video")
            self.assertNotEqual(path.name, upload.name)
            self.assertEqual(command[0], "ffprobe")
            self.assertIn("V:0", command)
            self.assertEqual(options["timeout"], 15)
            return probe_output(metadata())

        with patch(RUN_PROBE, side_effect=run) as probe:
            validate_video_upload(upload)
        self.assertFalse(Path(probe.call_args.args[0][-1]).exists())
        self.assertEqual(upload.tell(), 0)

    def test_disk_backed_uploads_use_their_existing_temporary_path(self):
        """Probe disk-backed uploads in place using their temporary paths."""
        upload = TemporaryUploadedFile("clip.mp4", "video/mp4", 5, None)
        self.addCleanup(upload.close)
        upload.write(b"video")
        upload.seek(0)
        with patch(RUN_PROBE, return_value=probe_output(metadata())) as probe:
            validate_video_upload(upload)
        self.assertEqual(probe.call_args.args[0][-1], upload.temporary_file_path())
        self.assertEqual(upload.tell(), 0)

    def test_bad_extension_and_oversize_are_rejected_before_probe(self):
        """Reject the wrong extension and excessive size before FFprobe runs."""
        large = SimpleUploadedFile("clip.mp4", b"video")
        large.size = MAX_UPLOAD_BYTES + 1
        with patch(RUN_PROBE) as probe:
            self.assert_rejected(SimpleUploadedFile("clip.mov", b"video"), "extension")
            self.assert_rejected(large, "size")
            probe.assert_not_called()

    def test_renamed_non_mp4_containers_are_rejected(self):
        """Check the detected container even when the file is named MP4."""
        cases = [
            {**metadata(), "format": {"format_name": "matroska"}},
            metadata(brand="qt  "),
            metadata(brand="3gp6"),
            metadata(brand=""),
            metadata(brand="m4a "),
        ]
        for data in cases:
            with (
                self.subTest(data=data),
                patch(RUN_PROBE, return_value=probe_output(data)),
            ):
                self.assert_rejected(
                    SimpleUploadedFile("clip.mp4", b"video"), "container"
                )

    def test_missing_video_and_insufficient_height_are_rejected(self):
        """Require a video stream with enough visible height."""
        for data in ({**metadata(), "streams": []}, metadata(width=1280, height=720)):
            with (
                self.subTest(data=data),
                patch(RUN_PROBE, return_value=probe_output(data)),
            ):
                self.assert_rejected(
                    SimpleUploadedFile("clip.mp4", b"video"), "resolution"
                )

    def test_rotation_changes_the_height_used_for_validation(self):
        """Apply rotation metadata before comparing the source height."""
        rotated = metadata(width=1080, height=1920)
        rotated["streams"][0]["side_data_list"] = [{"rotation": -90}]
        with patch(RUN_PROBE, return_value=probe_output(rotated)):
            validate_video_upload(SimpleUploadedFile("clip.mp4", b"video"))
        rotated["streams"][0]["width"] = 720
        with patch(RUN_PROBE, return_value=probe_output(rotated)):
            self.assert_rejected(SimpleUploadedFile("clip.mp4", b"video"), "resolution")

    def test_unsupported_rotation_is_rejected(self):
        """Reject rotation values outside the supported orientations."""
        for rotation in (29, "unknown"):
            data = metadata()
            data["streams"][0]["tags"] = {"rotate": rotation}
            with (
                self.subTest(rotation=rotation),
                patch(RUN_PROBE, return_value=probe_output(data)),
            ):
                self.assert_rejected(
                    SimpleUploadedFile("clip.mp4", b"video"), "resolution"
                )

    def test_odd_dimensions_at_the_minimum_height_are_allowed(self):
        """Accept an odd width when the source meets the minimum height."""
        with patch(
            RUN_PROBE, return_value=probe_output(metadata(width=1919, height=1081))
        ):
            validate_video_upload(SimpleUploadedFile("clip.mp4", b"video"))

    def test_unknown_or_out_of_range_duration_is_rejected(self):
        """Require a known positive duration within the upload limit."""
        for duration in ("0", "NaN", "301", "N/A"):
            with (
                self.subTest(duration=duration),
                patch(
                    RUN_PROBE, return_value=probe_output(metadata(duration=duration))
                ),
            ):
                self.assert_rejected(
                    SimpleUploadedFile("clip.mp4", b"video"), "duration"
                )

    def test_invalid_probe_results_become_validation_errors(self):
        """Convert failed or malformed FFprobe output into a validation error."""
        cases = (
            CalledProcessError(1, ["ffprobe"]),
            TimeoutExpired(["ffprobe"], 15),
            FileNotFoundError("ffprobe"),
            CompletedProcess(args=[], returncode=0, stdout=b"not JSON"),
            probe_output([]),
        )
        for result in cases:
            options = (
                {"side_effect": result}
                if isinstance(result, Exception)
                else {"return_value": result}
            )
            with self.subTest(result=result), patch(RUN_PROBE, **options):
                upload = SimpleUploadedFile("clip.mp4", b"video")
                self.assert_rejected(upload, "probe")
                self.assertEqual(upload.tell(), 0)


class VideoStorageTests(TestCase):
    """Check that source and thumbnail files use distinct storage paths."""

    def test_source_has_a_private_path_and_thumbnail_has_a_public_url(self):
        """Keep MP4 sources private while exposing thumbnail URLs."""
        with TemporaryDirectory() as root:
            private = Path(root) / "private"
            public = Path(root) / "public"
            stores = settings.STORAGES | {
                "default": {
                    "BACKEND": "django.core.files.storage.FileSystemStorage",
                    "OPTIONS": {"location": public},
                },
                "protected": {
                    "BACKEND": "core.storage.ProtectedFileStorage",
                    "OPTIONS": {"location": private},
                },
            }
            with (
                self.settings(STORAGES=stores),
                patch.object(
                    Video._meta.get_field("video_file"),
                    "storage",
                    storages["protected"],
                ),
            ):
                category = Category.objects.create(name="Drama")
                video = Video.objects.create(
                    category=category, title="Night Train", description="Drama"
                )
                video.video_file.save("user-file.mp4", ContentFile(b"video"))
                video.thumbnail.save("user-file.jpg", ContentFile(b"thumbnail"))
                source = f"videos/{video.pk}/original.mp4"
                thumb = f"thumbnails/{video.pk}.jpg"
                video.refresh_from_db()
                self.assertEqual(video.video_file.name, source)
                self.assertEqual(video.thumbnail.name, thumb)
                self.assertEqual((private / source).read_bytes(), b"video")
                self.assertEqual((public / thumb).read_bytes(), b"thumbnail")
                self.assertFalse((public / source).exists())
                with self.assertRaisesMessage(ValueError, "no public URL"):
                    _ = video.video_file.url
                self.assertEqual(video.thumbnail.url, f"/media/{thumb}")

    def test_files_require_a_saved_video_id(self):
        """Require a database ID before deriving video file names."""
        video = Video(title="Night Train", description="Drama")
        for field in (video.video_file, video.thumbnail):
            with self.subTest(field=field.field.name):
                with self.assertRaisesMessage(ValueError, "Save the video"):
                    field.save("user-file.mp4", ContentFile(b"video"), save=False)
