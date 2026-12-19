"""Verify authenticated HLS delivery through the public API routes."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.parse import urljoin

from django.test import override_settings
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import AccessToken

from auth_app.api.cookies import ACCESS_COOKIE_NAME
from auth_app.models import User
from core.storage import ProtectedFileStorage
from video_app.models import Category, Video, VideoStatus

ORIGIN = "http://127.0.0.1:5500"
RESOLUTIONS = ("480p", "720p", "1080p")
PLAYLIST = (
    "#EXTM3U\n#EXT-X-VERSION:3\n#EXT-X-TARGETDURATION:6\n"
    "#EXT-X-MEDIA-SEQUENCE:0\n#EXT-X-PLAYLIST-TYPE:VOD\n"
    "#EXTINF:6.000,\n000.ts\n#EXT-X-ENDLIST\n"
)
SEGMENT = b"\x47\x00\x80\xff"


@override_settings(CORS_ALLOWED_ORIGINS=[ORIGIN])
class VideoStreamingTests(APITestCase):
    """Verify protected playlist and segment responses for ready videos."""

    @classmethod
    def setUpTestData(cls):
        """Create the authenticated viewer and ready video fixture."""
        cls.viewer = User.objects.create_user(email="stream@example.test")
        category = Category.objects.create(name="Drama")
        cls.video = Video.objects.create(
            category=category, title="Course clip", status=VideoStatus.READY
        )

    def setUp(self):
        """Prepare private playlists and segments for each supported resolution."""
        self.storage_root = Path(self.enterContext(TemporaryDirectory()))
        storage = ProtectedFileStorage(location=self.storage_root)
        self.enterContext(
            patch.object(Video._meta.get_field("video_file"), "storage", storage)
        )
        self.base_url = f"/api/video/{self.video.pk}/"
        self.video_root = self.storage_root / "videos" / str(self.video.pk)
        for resolution in RESOLUTIONS:
            directory = self.video_root / resolution
            directory.mkdir(parents=True)
            (directory / "index.m3u8").write_text(PLAYLIST, encoding="utf-8")
            (directory / "000.ts").write_bytes(SEGMENT + resolution.encode())

    def authenticate(self):
        """Attach the viewer's JWT as the access cookie."""
        self.client.cookies[ACCESS_COOKIE_NAME] = str(AccessToken.for_user(self.viewer))

    def test_playlists_link_to_streamed_segments_for_every_resolution(self):
        """Connect every playlist variant to its authenticated segment routes."""
        self.authenticate()
        for resolution in RESOLUTIONS:
            with self.subTest(resolution=resolution):
                url = self.base_url + f"{resolution}/index.m3u8"
                playlist = self.client.get(url, HTTP_ORIGIN=ORIGIN)
                self.assertEqual(playlist.status_code, 200)
                self.assertEqual(
                    playlist["Content-Type"], "application/vnd.apple.mpegurl"
                )
                self.assertEqual(
                    playlist.content.decode(), PLAYLIST.replace("000.ts", "000.ts/")
                )
                segment_url = urljoin(url, playlist.content.decode().splitlines()[-2])
                segment = self.client.get(segment_url, HTTP_ORIGIN=ORIGIN)
                self.assertEqual(segment.status_code, 200)
                self.assertTrue(segment.streaming)
                self.assertEqual(segment["Content-Type"], "video/MP2T")
                self.assertEqual(
                    b"".join(segment.streaming_content), SEGMENT + resolution.encode()
                )
                self.assertTrue(segment.closed)
                for response in (playlist, segment):
                    self.assertIn("no-store", response["Cache-Control"])
                    self.assertEqual(response["Access-Control-Allow-Origin"], ORIGIN)
                    self.assertEqual(
                        response["Access-Control-Allow-Credentials"], "true"
                    )
                self.assertEqual(
                    (self.video_root / resolution / "index.m3u8").read_text(), PLAYLIST
                )

    def test_cookie_is_required_for_both_routes(self):
        """Require an access cookie for playlists and individual segments."""
        for token in (None, "invalid"):
            if token:
                self.client.cookies[ACCESS_COOKIE_NAME] = token
            for name in ("index.m3u8", "000.ts/"):
                with self.subTest(token=token, name=name):
                    self.assertEqual(
                        self.client.get(self.base_url + "720p/" + name).status_code, 401
                    )

    def test_missing_unready_or_unsupported_media_returns_404(self):
        """Return not found for unavailable files, videos or resolutions."""
        self.authenticate()
        urls = (
            "/api/video/0/720p/index.m3u8",
            self.base_url + "360p/index.m3u8",
            self.base_url + "360p/000.ts/",
            self.base_url + "720p/999.ts/",
            self.base_url + "720p/original.mp4/",
            self.base_url + "720p/00.ts/",
        )
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 404)
        self.video.status = VideoStatus.PROCESSING
        self.video.save(update_fields=["status"])
        for name in ("index.m3u8", "000.ts/"):
            self.assertEqual(
                self.client.get(self.base_url + "720p/" + name).status_code, 404
            )

    def test_missing_playlist_and_directory_in_place_of_segment_return_404(self):
        """Reject a missing playlist and any segment path that is a directory."""
        self.authenticate()
        directory = self.video_root / "720p"
        (directory / "index.m3u8").unlink()
        (directory / "001.ts").mkdir()
        for name in ("index.m3u8", "001.ts/"):
            self.assertEqual(
                self.client.get(self.base_url + "720p/" + name).status_code, 404
            )

    def test_symlink_cannot_expose_another_file(self):
        """Keep unrelated files inaccessible through video storage links."""
        self.authenticate()
        original = self.video_root / "original.mp4"
        original.write_bytes(SEGMENT)
        for name in ("index.m3u8", "000.ts"):
            path = self.video_root / "720p" / name
            path.unlink()
            path.symlink_to(original)
        for name in ("index.m3u8", "000.ts/"):
            self.assertEqual(
                self.client.get(self.base_url + "720p/" + name).status_code, 404
            )

    def test_malformed_playlists_and_non_segment_uris_return_404(self):
        """Reject malformed manifests and unexpected playlist references."""
        self.authenticate()
        playlist = self.video_root / "720p" / "index.m3u8"
        for content in (
            b"\xff",
            b"",
            PLAYLIST.replace("000.ts", "other.ts").encode(),
            PLAYLIST.replace(
                "000.ts", '#EXT-X-KEY:METHOD=AES-128,URI="key"\n000.ts'
            ).encode(),
        ):
            with self.subTest(content=content):
                playlist.write_bytes(content)
                self.assertEqual(
                    self.client.get(self.base_url + "720p/index.m3u8").status_code, 404
                )
