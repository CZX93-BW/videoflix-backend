"""Store API tokens in cookies with the agreed path and lifetime."""

from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken

ACCESS_COOKIE_NAME = "access_token"
REFRESH_COOKIE_NAME = "refresh_token"
AUTH_COOKIE_PATH = "/api/"


def set_token_cookie(response, name, token):
    """Apply the token lifetime and shared cookie policy."""
    response.set_cookie(
        name,
        str(token),
        max_age=int(token.lifetime.total_seconds()),
        path=AUTH_COOKIE_PATH,
        secure=settings.AUTH_COOKIE_SECURE,
        httponly=True,
        samesite="Lax",
    )


def set_login_cookies(response, user):
    """Issue a refresh token and its access token for a verified user."""
    refresh = RefreshToken.for_user(user)
    set_token_cookie(response, ACCESS_COOKIE_NAME, refresh.access_token)
    set_token_cookie(response, REFRESH_COOKIE_NAME, refresh)
