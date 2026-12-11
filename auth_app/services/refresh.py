"""Issue a new access token from an eligible refresh token."""

from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.tokens import RefreshToken


def refresh_access_token(raw_token):
    """Validate refresh expiry, blacklist status and the current account."""
    refresh = RefreshToken(raw_token)
    JWTAuthentication().get_user(refresh)
    return refresh.access_token
