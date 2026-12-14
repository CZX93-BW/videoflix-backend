"""Serve the authenticated video catalogue."""

import logging

from django.db import DatabaseError
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.response import Response

from video_app.api.serializers import VideoListSerializer
from video_app.models import Video, VideoStatus

logger = logging.getLogger(__name__)


@method_decorator(never_cache, name="dispatch")
class VideoListView(ListAPIView):
    """List ready videos using the API's access-cookie authentication."""

    queryset = Video.objects.filter(status=VideoStatus.READY).select_related("category")
    serializer_class = VideoListSerializer
    pagination_class = None

    def list(self, request, *args, **kwargs):
        """Keep database errors out of the catalogue response."""
        try:
            return super().list(request, *args, **kwargs)
        except DatabaseError:
            logger.exception("Could not load the video catalogue.")
            return Response(
                {"detail": "Unable to load videos."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
