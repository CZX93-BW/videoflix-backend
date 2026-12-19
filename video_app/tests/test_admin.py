"""Check the staff workflow for adding and editing video sources."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError
from django.test import Client, TestCase
from django.urls import reverse

from auth_app.models import User
from core.storage import ProtectedFileStorage
from video_app.models import Category, Video, VideoStatus


class VideoAdminTests(TestCase):
    """Check upload validation, storage and permissions in Django Admin."""

    @classmethod
    def setUpTestData(cls):
        """Create the administrator and category used by the Admin tests."""
        cls.admin = User.objects.create_superuser(
            "admin", "admin@example.test", "training-password"
        )
        cls.category = Category.objects.create(name="Drama")
        cls.add_video = reverse("admin:video_app_video_add")

    def setUp(self):
        """Prepare the Admin client, upload paths and private test storage."""
        self.client.force_login(self.admin)
        directory = self.enterContext(TemporaryDirectory())
        self.root = Path(directory)
        self.enterContext(
            patch.object(
                Video._meta.get_field("video_file"),
                "storage",
                ProtectedFileStorage(location=self.root),
            )
        )

    def video_data(self, **overrides):
        """Build valid video metadata for the admin add form."""
        return {
            "category": self.category.pk,
            "title": "Night Train",
            "description": "A drama set on a train.",
            **overrides,
        }

    def source_upload(self):
        """Build an MP4 upload suitable for the test client."""
        return SimpleUploadedFile("upload.mp4", b"video")

    def test_create_category_in_admin(self):
        """Save a new category through the Admin add form."""
        response = self.client.post(
            reverse("admin:video_app_category_add"), {"name": "Documentary"}
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Category.objects.filter(name="Documentary").exists())

    def test_upload_stores_the_source_and_keeps_video_pending(self):
        """Save the uploaded source and keep the video pending conversion."""
        data = self.video_data(source=self.source_upload(), status=VideoStatus.READY)
        with patch("video_app.admin.validate_video_upload") as validate:
            response = self.client.post(self.add_video, data)
        self.assertEqual(response.status_code, 302)
        validate.assert_called_once()
        video = Video.objects.get()
        self.assertEqual(video.status, VideoStatus.PENDING)
        self.assertEqual(video.video_file.name, f"videos/{video.pk}/original.mp4")
        self.assertEqual((self.root / video.video_file.name).read_bytes(), b"video")
        self.assertFalse(video.thumbnail)

    def test_missing_and_invalid_uploads_do_not_create_records(self):
        """Reject absent or invalid files before saving video records."""
        error = ValidationError("The file contains no video track.")
        with patch("video_app.admin.validate_video_upload", side_effect=error) as probe:
            missing = self.client.post(self.add_video, self.video_data())
            self.assertFormError(
                missing.context["adminform"].form, "source", "This field is required."
            )
            rejected = self.client.post(
                self.add_video, self.video_data(source=self.source_upload())
            )
        self.assertFormError(
            rejected.context["adminform"].form, "source", error.message
        )
        probe.assert_called_once()
        self.assertFalse(Video.objects.exists())
        self.assertEqual(list(self.root.iterdir()), [])

    def test_existing_metadata_can_receive_its_first_source(self):
        """Attach the first source to an existing metadata record."""
        video = Video.objects.create(**self.video_data(category=self.category))
        url = reverse("admin:video_app_video_change", args=[video.pk])
        with patch("video_app.admin.validate_video_upload"):
            response = self.client.post(
                url, self.video_data(source=self.source_upload())
            )
        self.assertEqual(response.status_code, 302)
        video.refresh_from_db()
        self.assertEqual(video.video_file.name, f"videos/{video.pk}/original.mp4")

    def test_edit_keeps_the_existing_source_without_rendering_its_path(self):
        """Preserve the source during edits and keep its location private."""
        video = Video.objects.create(**self.video_data(category=self.category))
        upload = self.source_upload()
        video.video_file.save(upload.name, upload)
        url = reverse("admin:video_app_video_change", args=[video.pk])
        page = self.client.get(url)
        self.assertEqual(page.status_code, 200)
        self.assertNotContains(page, video.video_file.name)
        self.assertTrue(page.context["adminform"].form.fields["source"].disabled)

        other = SimpleUploadedFile("replacement.mp4", b"replacement")
        with patch("video_app.admin.validate_video_upload") as validate:
            response = self.client.post(
                url, self.video_data(title="Edited", source=other)
            )
        self.assertEqual(response.status_code, 302)
        validate.assert_not_called()
        video.refresh_from_db()
        self.assertEqual(video.title, "Edited")
        self.assertEqual((self.root / video.video_file.name).read_bytes(), b"video")
        self.assertEqual(len(list(self.root.rglob("*.mp4"))), 1)

    def test_failed_file_reference_update_rolls_back_and_removes_source(self):
        """Undo the record update and remove the source on save failure."""
        save = Video.save

        def fail_file_reference(instance, *args, **kwargs):
            """Raise a database error during the file reference update."""
            if kwargs.get("update_fields") == ("video_file",):
                raise IntegrityError("Cannot write the file reference")
            return save(instance, *args, **kwargs)

        with (
            patch("video_app.admin.validate_video_upload"),
            patch.object(Video, "save", fail_file_reference),
            self.assertRaises(IntegrityError),
        ):
            self.client.post(
                self.add_video, self.video_data(source=self.source_upload())
            )
        self.assertFalse(Video.objects.exists())
        self.assertEqual(list(self.root.rglob("*.mp4")), [])

    def test_processing_video_cannot_be_deleted(self):
        """Prevent deletion while a worker is processing the video."""
        video = Video.objects.create(**self.video_data(category=self.category))
        upload = self.source_upload()
        video.video_file.save(upload.name, upload)
        video.status = VideoStatus.PROCESSING
        video.save(update_fields=("status",))
        url = reverse("admin:video_app_video_delete", args=[video.pk])
        self.assertEqual(self.client.post(url, {"post": "yes"}).status_code, 403)
        self.assertTrue(Video.objects.filter(pk=video.pk).exists())
        self.assertTrue((self.root / video.video_file.name).exists())

        draft = Video.objects.create(**self.video_data(category=self.category))
        url = reverse("admin:video_app_video_delete", args=[draft.pk])
        self.assertEqual(self.client.post(url, {"post": "yes"}).status_code, 302)
        self.assertFalse(Video.objects.filter(pk=draft.pk).exists())

    def test_upload_requires_admin_permission_and_csrf(self):
        """Require Admin model permission and a valid CSRF token for uploads."""
        staff = User.objects.create_user(
            "staff", "staff@example.test", "training-password", is_staff=True
        )
        self.client.force_login(staff)
        self.assertEqual(
            self.client.post(self.add_video, self.video_data()).status_code, 403
        )
        guarded = Client(enforce_csrf_checks=True)
        guarded.force_login(self.admin)
        self.assertEqual(
            guarded.post(self.add_video, self.video_data()).status_code, 403
        )
        self.assertFalse(Video.objects.exists())
