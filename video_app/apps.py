"""Configure the video catalogue application."""

from django.apps import AppConfig


class VideoAppConfig(AppConfig):
    """Register the catalogue and its startup hooks with Django."""

    name = "video_app"

    def ready(self):
        """Connect cache invalidation for video and category changes."""
        from video_app.catalogue import register_catalogue_signals

        register_catalogue_signals()
