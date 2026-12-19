"""Verify logout cookie expiry and refresh token revocation."""

from datetime import timedelta

from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from auth_app.models import User

ORIGIN = "http://127.0.0.1:5500"
PASSWORD = "Video account password 42"
COOKIE_NAMES = {"access_token", "refresh_token"}


@override_settings(CORS_ALLOWED_ORIGINS=[ORIGIN], AUTH_COOKIE_SECURE=False)
class LogoutTests(APITestCase):
    """Check refresh revocation and cookie expiry during logout."""

    @classmethod
    def setUpTestData(cls):
        """Create the active account used to start API sessions."""
        cls.account = User.objects.create_user(
            email="viewer@example.test", password=PASSWORD
        )

    def setUp(self):
        """Resolve the logout and token refresh routes."""
        self.url = reverse("auth:logout")

    def logout(self):
        """Submit logout from the trusted frontend origin."""
        return self.client.post(self.url, HTTP_ORIGIN=ORIGIN)

    def test_logout_revokes_the_refresh_and_expires_both_cookies(self):
        """Revoke the presented refresh token and clear both browser cookies."""
        login = self.client.post(
            reverse("auth:login"),
            {"email": self.account.email, "password": PASSWORD},
            format="json",
            HTTP_ORIGIN=ORIGIN,
        )
        self.assertEqual(login.status_code, 200)
        refresh_value = login.cookies["refresh_token"].value
        refresh = RefreshToken(refresh_value)
        other_session = RefreshToken.for_user(self.account)
        access = AccessToken.for_user(self.account)
        access.set_exp(lifetime=timedelta(seconds=-1))
        self.client.cookies["access_token"] = str(access)

        response = self.logout()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data,
            {
                "detail": "Logout successful! All tokens will be deleted. "
                "Refresh token is now invalid."
            },
        )
        self.assert_expired_cookies(response)
        self.assertTrue(
            BlacklistedToken.objects.filter(token__jti=refresh["jti"]).exists()
        )
        self.assertFalse(
            BlacklistedToken.objects.filter(token__jti=other_session["jti"]).exists()
        )
        refresh_url = reverse("auth:token-refresh")
        missing = self.client.post(refresh_url, HTTP_ORIGIN=ORIGIN)
        self.assertEqual(missing.status_code, 400)
        self.client.cookies["refresh_token"] = refresh_value
        revoked = self.client.post(refresh_url, HTTP_ORIGIN=ORIGIN)
        self.assertEqual(revoked.status_code, 401)

    def test_missing_refresh_returns_400_and_expires_both_cookies(self):
        """Return bad request and clear cookies when refresh is missing."""
        refresh = str(RefreshToken.for_user(self.account))
        response = self.client.post(
            self.url,
            {"refresh": refresh},
            format="json",
            HTTP_ORIGIN=ORIGIN,
            HTTP_AUTHORIZATION=f"Bearer {refresh}",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data, {"detail": "Refresh token missing."})
        self.assert_expired_cookies(response)
        self.assertFalse(BlacklistedToken.objects.exists())

    def test_invalid_expired_wrong_type_and_blacklisted_refresh_clear_cookies(self):
        """Expire cookies even when the presented refresh token is unusable."""
        expired = RefreshToken.for_user(self.account)
        expired.set_exp(lifetime=timedelta(seconds=-1))
        revoked = RefreshToken.for_user(self.account)
        revoked.blacklist()
        cases = {
            "invalid": "invalid-token",
            "expired": str(expired),
            "access token": str(revoked.access_token),
            "blacklisted": str(revoked),
        }
        for kind, token in cases.items():
            with self.subTest(kind=kind):
                self.client.cookies["refresh_token"] = token
                response = self.logout()
                self.assertEqual(response.status_code, 400)
                self.assertEqual(
                    response.data, {"detail": "Invalid or expired refresh token."}
                )
                self.assert_expired_cookies(response)
        self.assertEqual(BlacklistedToken.objects.count(), 1)

    @override_settings(AUTH_COOKIE_SECURE=True)
    def test_logout_clears_secure_cookies_with_identical_attributes(self):
        """Use matching Secure and scope attributes when expiring cookies."""
        self.client.cookies["refresh_token"] = str(RefreshToken.for_user(self.account))
        response = self.logout()
        self.assertEqual(response.status_code, 200)
        self.assert_expired_cookies(response, secure=True)

    def test_origin_guard_preserves_cookies_and_refresh_for_disallowed_requests(self):
        """Leave the session intact when the logout origin is rejected."""
        refresh = str(RefreshToken.for_user(self.account))
        self.client.cookies["refresh_token"] = refresh
        for headers in (
            {},
            {"HTTP_ORIGIN": "null"},
            {"HTTP_ORIGIN": "http://localhost:5500"},
        ):
            with self.subTest(headers=headers):
                response = self.client.post(self.url, **headers)
                self.assertEqual(response.status_code, 403)
                self.assertFalse(response.cookies)
        self.assertEqual(self.client.cookies["refresh_token"].value, refresh)
        self.assertFalse(BlacklistedToken.objects.exists())

    def test_allowed_frontend_can_preflight_without_logging_out(self):
        """Answer the frontend preflight without revoking its session."""
        self.client.cookies["refresh_token"] = str(RefreshToken.for_user(self.account))
        response = self.client.options(
            self.url, HTTP_ORIGIN=ORIGIN, HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["Access-Control-Allow-Origin"], ORIGIN)
        self.assertEqual(response.headers["Access-Control-Allow-Credentials"], "true")
        self.assertFalse(response.cookies)
        self.assertFalse(BlacklistedToken.objects.exists())

    def assert_expired_cookies(self, response, secure=False):
        """Check expiration and scope attributes on both authentication cookies."""
        self.assertIn("no-store", response.headers["Cache-Control"])
        self.assertEqual(set(response.cookies), COOKIE_NAMES)
        for cookie in response.cookies.values():
            self.assertEqual(cookie.value, "")
            self.assertEqual(int(cookie["max-age"]), 0)
            self.assertEqual(cookie["path"], "/api/")
            self.assertEqual(cookie["domain"], "")
            self.assertEqual(cookie["samesite"], "Lax")
            self.assertTrue(cookie["httponly"])
            self.assertEqual(bool(cookie["secure"]), secure)
