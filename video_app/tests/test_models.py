"""Verify video metadata, status and category integrity in PostgreSQL."""

from datetime import timedelta

from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase
from django.utils import timezone

from video_app.models import Category, Video, VideoStatus


class VideoModelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(name="Drama")

    def test_video_starts_pending_with_its_metadata(self):
        video = Video.objects.create(
            category=self.category, title="Night Train", description="A short drama."
        )
        saved = self.category.videos.get(pk=video.pk)

        self.assertEqual(saved.title, "Night Train")
        self.assertEqual(saved.description, "A short drama.")
        self.assertEqual(saved.status, VideoStatus.PENDING)
        self.assertIsNotNone(saved.created_at)
        self.assertGreaterEqual(saved.updated_at, saved.created_at)
        self.assertEqual(str(saved), "Night Train")
        self.assertEqual(str(self.category), "Drama")

    def test_category_name_must_not_be_empty_or_repeated(self):
        for name in ("", "Drama"):
            with (
                self.subTest(name=name),
                self.assertRaises(IntegrityError),
                transaction.atomic(),
            ):
                Category.objects.create(name=name)

    def test_a_category_with_a_video_is_protected_from_deletion(self):
        video = Video.objects.create(
            category=self.category, title="Night Train", description="A short drama."
        )

        with self.assertRaises(ProtectedError):
            self.category.delete()

        self.assertTrue(
            Video.objects.filter(pk=video.pk, category=self.category).exists()
        )
        self.assertTrue(Category.objects.filter(pk=self.category.pk).exists())

    def test_empty_titles_and_unknown_states_are_rejected(self):
        for values in ({"title": ""}, {"status": "unknown"}):
            fields = {
                "category": self.category,
                "title": "Night Train",
                "description": "A short drama.",
                **values,
            }
            with (
                self.subTest(values=values),
                self.assertRaises(IntegrityError),
                transaction.atomic(),
            ):
                Video.objects.create(**fields)

    def test_videos_sort_by_creation_date_then_by_newer_id(self):
        earlier, first, second = [
            Video.objects.create(category=self.category, title=title, description=title)
            for title in ("Old", "First", "Second")
        ]
        now = timezone.now()
        Video.objects.filter(pk=earlier.pk).update(created_at=now - timedelta(days=1))
        Video.objects.filter(pk__in=[first.pk, second.pk]).update(created_at=now)

        self.assertEqual(
            list(Video.objects.values_list("pk", flat=True)),
            [second.pk, first.pk, earlier.pk],
        )
