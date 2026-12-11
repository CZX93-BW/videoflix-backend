"""Authenticate API requests with the access cookie."""

from rest_framework_simplejwt.authentication import JWTAuthentication

from auth_app.api.cookies import ACCESS_COOKIE_NAME


class CookieJWTAuthentication(JWTAuthentication):
    """Use SimpleJWT validation for the access token sent in the cookie."""

    def authenticate(self, request):
        raw_token = request.COOKIES.get(ACCESS_COOKIE_NAME)
        if not raw_token:
            return None
        token = self.get_validated_token(raw_token)
        return self.get_user(token), token
