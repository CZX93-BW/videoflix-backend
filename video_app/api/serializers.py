"""Represent ready videos for the course dashboard."""

from rest_framework import serializers

from video_app.models import Video


class VideoListSerializer(serializers.ModelSerializer):
    """Expose catalogue metadata and the public thumbnail URL only."""

    category = serializers.CharField(source="category.name", read_only=True)
    thumbnail_url = serializers.FileField(source="thumbnail", read_only=True)

    class Meta:
        """Select the read-only fields used by the course dashboard."""

        model = Video
        fields = (
            "id",
            "created_at",
            "title",
            "description",
            "thumbnail_url",
            "category",
        )
        read_only_fields = fields
