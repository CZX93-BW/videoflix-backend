"""Storage for files served through the authenticated video API."""

from django.core.files.storage import FileSystemStorage


class ProtectedFileStorage(FileSystemStorage):
    """Store private files outside Django's public media directory."""

    def url(self, name):
        """Keep private files out of public storage URLs."""
        raise ValueError("Protected files have no public URL.")
