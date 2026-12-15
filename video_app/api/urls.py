"""Video API routes for the course frontend."""

from django.urls import path

from video_app.api.views import HlsPlaylistView, HlsSegmentView, VideoListView

app_name = "video"

urlpatterns = [
    path("", VideoListView.as_view(), name="video-list"),
    path(
        "<int:movie_id>/<str:resolution>/index.m3u8",
        HlsPlaylistView.as_view(),
        name="hls-playlist",
    ),
    path(
        "<int:movie_id>/<str:resolution>/<str:segment>/",
        HlsSegmentView.as_view(),
        name="hls-segment",
    ),
]
