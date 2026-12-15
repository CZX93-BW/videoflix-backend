"""Serve the authenticated video catalogue and HLS media."""

import logging

from django.db import DatabaseError
from django.http import FileResponse, HttpResponse
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from video_app.api.serializers import VideoListSerializer
from video_app.catalogue import cached_catalogue
from video_app.models import Video, VideoStatus
from video_app.streaming import open_segment, read_playlist

logger = logging.getLogger(__name__)


def add_thumbnail_origin(request, entry):
    """Build the public URL for this request without changing cached data."""
    url = entry["thumbnail_url"]
    return {**entry, "thumbnail_url": request.build_absolute_uri(url) if url else None}


@method_decorator(never_cache, name="dispatch")
class VideoListView(ListAPIView):
    """List ready videos using the API's access-cookie authentication."""

    queryset = Video.objects.filter(status=VideoStatus.READY).select_related("category")
    serializer_class = VideoListSerializer
    pagination_class = None

    def load_catalogue(self):
        """Serialize ready videos without request-specific thumbnail hosts."""
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True, context={})
        return list(serializer.data)

    def list(self, request, *args, **kwargs):
        """Keep database errors out of the catalogue response."""
        try:
            entries = cached_catalogue(self.load_catalogue)
            return Response([add_thumbnail_origin(request, entry) for entry in entries])
        except DatabaseError:
            logger.exception("Could not load the video catalogue.")
            return Response(
                {"detail": "Unable to load videos."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


@method_decorator(never_cache, name="dispatch")
class HlsPlaylistView(APIView):
    """Serve the playlist for an authenticated request and one resolution."""

    def get(self, request, movie_id, resolution):
        """Return the VOD playlist with segment URLs for the course player."""
        playlist = read_playlist(movie_id, resolution)
        return HttpResponse(playlist, content_type="application/vnd.apple.mpegurl")


@method_decorator(never_cache, name="dispatch")
class HlsSegmentView(APIView):
    """Stream a private MPEG-TS segment after cookie authentication."""

    def get(self, request, movie_id, resolution, segment):
        """Send the file in chunks and let Django close it after streaming."""
        return FileResponse(
            open_segment(movie_id, resolution, segment), content_type="video/MP2T"
        )
