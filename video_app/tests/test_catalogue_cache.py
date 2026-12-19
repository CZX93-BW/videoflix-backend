"""Verify the catalogue cache against isolated Redis and PostgreSQL data."""

from unittest.mock import patch
from uuid import uuid4

from django.conf import settings
from django.core.cache import cache
from django.db import transaction
from django.urls import reverse
from redis.exceptions import ConnectionError as RedisConnectionError
from rest_framework.test import APIClient, APITransactionTestCase
from rest_framework_simplejwt.tokens import AccessToken

from auth_app.api.cookies import ACCESS_COOKIE_NAME
from auth_app.models import User
from video_app.api.views import VideoListView
from video_app.catalogue import catalogue_cache_key
from video_app.models import Category, Video, VideoStatus


class CatalogueCacheTests(APITransactionTestCase):
    """Check Redis caching, invalidation and recovery for the catalogue."""

    def setUp(self):
        """Prepare isolated cache state and the authenticated API client."""
        cache_config = {
            **settings.CACHES["default"],
            "KEY_PREFIX": f"catalogue-test-{uuid4().hex}",
        }
        self.enterContext(self.settings(CACHES={"default": cache_config}))
        self.addCleanup(cache.delete_pattern, "video-catalogue:*")
        self.viewer = User.objects.create_user(email="cache@example.test")
        self.client.force_authenticate(user=self.viewer)
        self.url = reverse("video:video-list")
        self.category = Category.objects.create(name="Drama")
        self.video = self.create_video("First")

    def create_video(self, title, *, status=VideoStatus.READY):
        """Create a video for exercising catalogue cache updates."""
        video = Video.objects.create(category=self.category, title=title, status=status)
        video.thumbnail = f"thumbnails/{video.pk}.jpg"
        video.save(update_fields=("thumbnail",))
        return video

    def get_videos(self, **headers):
        """Request the catalogue with the supplied request settings."""
        response = self.client.get(self.url, **headers)
        self.assertEqual(response.status_code, 200)
        return response.json()

    def test_cache_hit_skips_catalogue_query_and_uses_request_host(self):
        """Read stored metadata and use the current host for thumbnail URLs."""
        with self.assertNumQueries(1):
            first = self.get_videos(HTTP_HOST="localhost:8000")
        with self.assertNumQueries(0):
            second = self.get_videos(HTTP_HOST="127.0.0.1:8000", secure=True)
        suffix = f"/media/thumbnails/{self.video.pk}.jpg"
        self.assertEqual(first[0]["thumbnail_url"], f"http://localhost:8000{suffix}")
        self.assertEqual(second[0]["thumbnail_url"], f"https://127.0.0.1:8000{suffix}")
        key = catalogue_cache_key()
        self.assertEqual(cache.get(key)[0]["thumbnail_url"], suffix)
        self.assertGreater(cache.ttl(key), 890)
        self.assertLessEqual(cache.ttl(key), 900)

    def test_authenticated_empty_catalogue_is_cached(self):
        """Cache an empty catalogue for authenticated viewers."""
        self.video.delete()
        with self.assertNumQueries(1):
            self.assertEqual(self.get_videos(), [])
        with self.assertNumQueries(0):
            self.assertEqual(self.get_videos(), [])

    def test_cache_hit_still_requires_an_access_cookie(self):
        """Require authentication even when cached results already exist."""
        self.get_videos()
        anonymous = APIClient()
        with patch("video_app.api.views.cached_catalogue") as get_catalogue:
            self.assertEqual(anonymous.get(self.url).status_code, 401)
        get_catalogue.assert_not_called()
        anonymous.cookies[ACCESS_COOKIE_NAME] = str(AccessToken.for_user(self.viewer))
        self.assertEqual(anonymous.get(self.url).status_code, 200)

    def test_video_create_edit_and_delete_invalidate_the_list(self):
        """Invalidate the catalogue after committed changes to a video."""
        self.assertEqual([item["title"] for item in self.get_videos()], ["First"])
        second = self.create_video("Second")
        self.assertEqual(
            [item["title"] for item in self.get_videos()], ["Second", "First"]
        )
        second.title = "Renamed"
        second.save(update_fields=("title",))
        self.assertEqual(self.get_videos()[0]["title"], "Renamed")
        second.delete()
        self.assertEqual([item["title"] for item in self.get_videos()], ["First"])

    def test_category_rename_and_ready_transition_invalidate_the_list(self):
        """Refresh cached names and release new ready videos after commit."""
        pending = self.create_video("Converting", status=VideoStatus.PROCESSING)
        self.assertEqual(len(self.get_videos()), 1)
        self.category.name = "Comedy"
        self.category.save(update_fields=("name",))
        self.assertEqual(self.get_videos()[0]["category"], "Comedy")
        pending.status = VideoStatus.READY
        pending.save(update_fields=("status",))
        self.assertEqual(
            [item["title"] for item in self.get_videos()], ["Converting", "First"]
        )

    def test_rollback_cannot_invalidate_or_cache_uncommitted_catalogue_data(self):
        """Keep cached catalogue state consistent when a transaction rolls back."""
        originals = self.get_videos()
        old_key = catalogue_cache_key()
        with transaction.atomic():
            self.video.title = "Uncommitted"
            self.video.save(update_fields=("title",))
            self.assertEqual(catalogue_cache_key(), old_key)
            self.assertEqual(self.get_videos()[0]["title"], "Uncommitted")
            transaction.set_rollback(True)
        self.assertEqual(catalogue_cache_key(), old_key)
        with self.assertNumQueries(0):
            self.assertEqual(self.get_videos(), originals)

    def test_population_in_progress_cannot_restore_an_invalidated_catalogue(self):
        """Prevent an in-flight response from repopulating a newer generation."""
        load = VideoListView.load_catalogue

        def load_then_update(view):
            """Commit a video change while earlier catalogue data is being read."""
            old = load(view)
            self.video.title = "Current"
            self.video.save(update_fields=("title",))
            return old

        with patch.object(VideoListView, "load_catalogue", load_then_update):
            self.assertEqual(self.get_videos()[0]["title"], "First")
        self.assertEqual(self.get_videos()[0]["title"], "Current")

    def test_redis_read_and_write_errors_fall_back_to_the_database(self):
        """Return database results when Redis rejects reads or writes."""
        catalogue_cache_key()
        for method in ("get", "set"):
            backend_patch = f"django_redis.cache.RedisCache.{method}"
            with (
                self.subTest(method=method),
                patch(
                    backend_patch, side_effect=RedisConnectionError("Redis unavailable")
                ),
                self.assertLogs("video_app.catalogue", level="WARNING"),
                self.assertNumQueries(1),
            ):
                self.assertEqual(self.get_videos()[0]["title"], "First")

    def test_redis_invalidation_error_does_not_break_a_saved_video(self):
        """Keep the successful video update when invalidation fails."""
        with (
            patch(
                "django_redis.cache.RedisCache.set", side_effect=RedisConnectionError
            ),
            self.assertLogs("video_app.catalogue", level="WARNING"),
        ):
            self.video.title = "Saved"
            self.video.save(update_fields=("title",))
        self.video.refresh_from_db()
        self.assertEqual(self.video.title, "Saved")
