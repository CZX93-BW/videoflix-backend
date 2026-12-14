"""Video API routes for the course frontend."""

from django.urls import path

from video_app.api.views import VideoListView

app_name = "video"

urlpatterns = [
    path("", VideoListView.as_view(), name="video-list"),
]
