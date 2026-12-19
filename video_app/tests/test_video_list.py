"""Verify the course video-list contract with real cookie authentication."""

from datetime import UTC, datetime, timedelta
from unittest.mock import patch

from django.db import DatabaseError
from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from auth_app.api.cookies import ACCESS_COOKIE_NAME
from auth_app.models import User
from video_app.models import Category, Video, VideoStatus

ORIGIN = "http://127.0.0.1:5500"
BACKEND_HOST = "127.0.0.1:8000"
PASSWORD = "Video account password 42"
CREATED = datetime(2026, 12, 14, 10, 0, tzinfo=UTC)


@override_settings(CORS_ALLOWED_ORIGINS=[ORIGIN], AUTH_COOKIE_SECURE=False)
class VideoListTests(APITestCase):
    """Verify the authenticated catalogue and its response contract."""

    @classmethod
    def setUpTestData(cls):
        """Create the viewer and the catalogue categories."""
        cls.viewer = User.objects.create_user(
            email="viewer@example.test", password=PASSWORD
        )
        cls.drama = Category.objects.create(name="Drama")
        cls.romance = Category.objects.create(name="Romance")

    def setUp(self):
        """Resolve the video-list endpoint for each test."""
        self.url = reverse("video:video-list")

    def authenticate(self):
        """Attach a valid access cookie for the catalogue viewer."""
        self.client.cookies[ACCESS_COOKIE_NAME] = str(AccessToken.for_user(self.viewer))

    def get_videos(self, **headers):
        """Request the catalogue with the test frontend and backend host."""
        return self.client.get(
            self.url, HTTP_HOST=BACKEND_HOST, HTTP_ORIGIN=ORIGIN, **headers
        )

    def create_video(
        self, title, *, category=None, status=VideoStatus.READY, created_at=CREATED
    ):
        """Create catalogue metadata with a controlled status and timestamp."""
        video = Video.objects.create(
            category=category or self.drama,
            title=title,
            description="Course test video.",
            status=status,
        )
        Video.objects.filter(pk=video.pk).update(
            created_at=created_at, thumbnail=f"thumbnails/{video.pk}.jpg"
        )
        return video

    def test_login_cookie_lists_ready_videos_in_order_with_exact_fields(self):
        """List only ready videos with stable order and the expected fields."""
        older = self.create_video("Older", created_at=CREATED - timedelta(days=1))
        earlier = self.create_video("Earlier")
        newest = self.create_video("Newest", category=self.romance)
        for status in (VideoStatus.PENDING, VideoStatus.PROCESSING, VideoStatus.FAILED):
            self.create_video(
                status, status=status, created_at=CREATED + timedelta(days=1)
            )
        login = self.client.post(
            reverse("auth:login"),
            {"email": self.viewer.email, "password": PASSWORD},
            format="json",
            HTTP_HOST=BACKEND_HOST,
            HTTP_ORIGIN=ORIGIN,
        )
        self.assertEqual(login.status_code, 200)
        response = self.get_videos()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [item["id"] for item in response.json()], [newest.pk, earlier.pk, older.pk]
        )
        self.assertEqual(
            response.json()[0],
            {
                "id": newest.pk,
                "created_at": "2026-12-14T10:00:00Z",
                "title": "Newest",
                "description": "Course test video.",
                "thumbnail_url": (
                    f"http://{BACKEND_HOST}/media/thumbnails/{newest.pk}.jpg"
                ),
                "category": "Romance",
            },
        )
        self.assertEqual(response.json()[1]["category"], "Drama")
        self.assertEqual(response.headers["Access-Control-Allow-Origin"], ORIGIN)
        self.assertEqual(response.headers["Access-Control-Allow-Credentials"], "true")
        self.assertIn("no-store", response.headers["Cache-Control"])

    def test_empty_catalogue_returns_an_empty_array(self):
        """Return an empty JSON array when no ready video is available."""
        self.create_video("Pending", status=VideoStatus.PENDING)
        self.authenticate()
        response = self.get_videos()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    def test_anonymous_and_bearer_only_requests_are_rejected(self):
        """Require a cookie for video metadata even if a bearer token is sent."""
        self.create_video("Private")
        self.assertEqual(self.get_videos().status_code, 401)
        token = AccessToken.for_user(self.viewer)
        response = self.get_videos(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.assertEqual(response.status_code, 401)
        self.assertNotContains(response, "Private", status_code=401)

    def test_expired_wrong_type_and_malformed_access_cookies_are_rejected(self):
        """Reject access cookies that do not contain a valid access token."""
        expired = AccessToken.for_user(self.viewer)
        expired.set_exp(lifetime=timedelta(seconds=-1))
        refresh = RefreshToken.for_user(self.viewer)
        for token in (expired, refresh, "malformed"):
            with self.subTest(token_type=type(token).__name__):
                self.client.cookies[ACCESS_COOKIE_NAME] = str(token)
                self.assertEqual(self.get_videos().status_code, 401)

    def test_catalogue_loads_categories_with_one_query(self):
        """Load category names together with the videos in one query."""
        self.create_video("Train")
        self.create_video("Garden", category=self.romance)
        self.client.force_authenticate(user=self.viewer)
        with self.assertNumQueries(1):
            response = self.get_videos()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 2)

    def test_catalogue_database_error_uses_a_generic_response(self):
        """Return a general server error without exposing database details."""
        self.authenticate()
        with (
            patch(
                "video_app.api.views.VideoListView.get_queryset",
                side_effect=DatabaseError("internal detail"),
            ),
            self.assertLogs("video_app.api.views", level="ERROR"),
        ):
            response = self.get_videos()
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json(), {"detail": "Unable to load videos."})
        self.assertNotContains(response, "internal detail", status_code=500)

    def test_video_list_does_not_handle_writes(self):
        """Limit the video-list route to reads."""
        self.authenticate()
        response = self.client.post(self.url, {}, format="json", HTTP_HOST=BACKEND_HOST)
        self.assertEqual(response.status_code, 405)
