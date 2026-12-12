"""Write and expire API cookies with the agreed scope and attributes."""

from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken

ACCESS_COOKIE_NAME = "access_token"
REFRESH_COOKIE_NAME = "refresh_token"
AUTH_COOKIE_PATH = "/api/"


def _write_auth_cookie(response, name, value, max_age):
    """Keep attributes consistent when issuing and expiring cookies."""
    response.set_cookie(
        name,
        value,
        max_age=max_age,
        path=AUTH_COOKIE_PATH,
        secure=settings.AUTH_COOKIE_SECURE,
        httponly=True,
        samesite="Lax",
    )


def set_token_cookie(response, name, token):
    """Store the token for its configured lifetime."""
    max_age = int(token.lifetime.total_seconds())
    _write_auth_cookie(response, name, str(token), max_age)


def set_login_cookies(response, user):
    """Issue a refresh token and its access token for a verified user."""
    refresh = RefreshToken.for_user(user)
    set_token_cookie(response, ACCESS_COOKIE_NAME, refresh.access_token)
    set_token_cookie(response, REFRESH_COOKIE_NAME, refresh)


def expire_auth_cookies(response):
    """Expire both cookies using the same path and attributes as login."""
    _write_auth_cookie(response, ACCESS_COOKIE_NAME, "", max_age=0)
    _write_auth_cookie(response, REFRESH_COOKIE_NAME, "", max_age=0)
