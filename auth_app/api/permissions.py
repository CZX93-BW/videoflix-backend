"""Restrict browser API writes to configured frontend origins."""

from django.conf import settings
from rest_framework.permissions import SAFE_METHODS, BasePermission


class TrustedOrigin(BasePermission):
    """Require an exact Origin on writes and allow preflight requests."""

    message = "Origin not allowed."

    def has_permission(self, request, view):
        """Allow safe methods and require a configured origin for writes."""
        if request.method in SAFE_METHODS:
            return True
        origin = request.headers.get("Origin")
        return (
            origin not in (None, "", "null") and origin in settings.CORS_ALLOWED_ORIGINS
        )
