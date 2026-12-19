"""Verify refresh and authentication through the JWT cookies."""

from datetime import timedelta

from django.test import override_settings
from django.urls import path, reverse
from rest_framework.response import Response
from rest_framework.test import APITestCase
from rest_framework.views import APIView
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from auth_app.models import User
from core.urls import urlpatterns as project_urls

ORIGIN = "http://127.0.0.1:5500"
PASSWORD = "Video account password 42"


class ProtectedTestView(APIView):
    """Use DRF defaults to verify access control without a production route."""

    def get(self, request):
        """Return the current account ID for access-cookie assertions."""
        return Response({"id": request.user.pk})


urlpatterns = [
    *project_urls,
    path("api/test-protected/", ProtectedTestView.as_view(), name="test-protected"),
]


@override_settings(
    ROOT_URLCONF=__name__, CORS_ALLOWED_ORIGINS=[ORIGIN], AUTH_COOKIE_SECURE=False
)
class RefreshTests(APITestCase):
    """Check cookie-only access and the refresh token lifecycle."""

    @classmethod
    def setUpTestData(cls):
        """Create the account used for refresh and access checks."""
        cls.account = User.objects.create_user(
            email="viewer@example.test", password=PASSWORD
        )

    def setUp(self):
        """Resolve the refresh and test-only protected routes."""
        self.refresh_url = reverse("auth:token-refresh")
        self.protected_url = reverse("test-protected")

    def refresh(self):
        """Request access renewal from the allowed origin."""
        return self.client.post(self.refresh_url, HTTP_ORIGIN=ORIGIN)

    def test_login_then_refresh_recovers_from_an_expired_access_cookie(self):
        """Restore access using a valid refresh cookie after access expires."""
        login = self.client.post(
            reverse("auth:login"),
            {"email": self.account.email, "password": PASSWORD},
            format="json",
            HTTP_ORIGIN=ORIGIN,
        )
        self.assertEqual(login.status_code, 200)
        original_access = AccessToken(login.cookies["access_token"].value)
        original_refresh = login.cookies["refresh_token"].value
        expired_access = AccessToken.for_user(self.account)
        expired_access.set_exp(lifetime=timedelta(seconds=-1))
        self.client.cookies["access_token"] = str(expired_access)
        self.assertEqual(self.client.get(self.protected_url).status_code, 401)

        response = self.refresh()
        self.assertEqual(response.status_code, 200)
        self.assertIn("no-store", response.headers["Cache-Control"])
        cookie = response.cookies["access_token"]
        self.assertEqual(
            response.data, {"detail": "Token refreshed", "access": cookie.value}
        )
        self.assertEqual(set(response.cookies), {"access_token"})
        self.assertTrue(cookie["httponly"])
        self.assertFalse(cookie["secure"])
        self.assertEqual(cookie["samesite"], "Lax")
        self.assertEqual(cookie["path"], "/api/")
        self.assertEqual(cookie["domain"], "")
        self.assertEqual(int(cookie["max-age"]), 1800)
        new_access = AccessToken(cookie.value)
        self.assertNotEqual(new_access["jti"], original_access["jti"])
        self.assertEqual(new_access["user_id"], str(self.account.pk))
        self.assertEqual(self.client.cookies["refresh_token"].value, original_refresh)
        self.assertEqual(OutstandingToken.objects.filter(user=self.account).count(), 1)
        self.assertEqual(
            self.client.get(self.protected_url).data, {"id": self.account.pk}
        )
        self.assertEqual(self.refresh().status_code, 200)

    def test_refresh_requires_cookie_and_ignores_body_and_bearer_header(self):
        """Accept refresh tokens only from the refresh cookie."""
        token = str(RefreshToken.for_user(self.account))
        response = self.client.post(
            self.refresh_url,
            {"refresh": token},
            format="json",
            HTTP_ORIGIN=ORIGIN,
            HTTP_AUTHORIZATION=f"Bearer {token}",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data, {"detail": "Refresh token missing."})
        self.assertIn("no-store", response.headers["Cache-Control"])
        self.assertFalse(response.cookies)

    def test_bad_expired_wrong_type_and_blacklisted_refresh_are_rejected(self):
        """Reject expired, revoked or otherwise unusable refresh tokens."""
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
                self.assert_invalid_refresh(self.refresh())

    def test_refresh_rejects_token_from_inactive_or_deleted_user(self):
        """Refuse access renewal for inactive or deleted accounts."""
        self.client.cookies["refresh_token"] = str(RefreshToken.for_user(self.account))
        self.account.is_active = False
        self.account.save(update_fields=["is_active"])
        self.assert_invalid_refresh(self.refresh())
        self.account.delete()
        self.assert_invalid_refresh(self.refresh())

    def test_wrong_origin_rejects_refresh_even_with_a_valid_cookie(self):
        """Check the request origin even when the refresh cookie is valid."""
        self.client.cookies["refresh_token"] = str(RefreshToken.for_user(self.account))
        response = self.client.post(
            self.refresh_url, HTTP_ORIGIN="http://localhost:5500"
        )
        self.assertEqual(response.status_code, 403)
        self.assertFalse(response.cookies)

    def test_refresh_allows_preflight_for_the_configured_origin(self):
        """Allow an authorized frontend to preflight the refresh request."""
        response = self.client.options(
            self.refresh_url,
            HTTP_ORIGIN=ORIGIN,
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["Access-Control-Allow-Origin"], ORIGIN)
        self.assertEqual(response.headers["Access-Control-Allow-Credentials"], "true")

    def test_protected_endpoint_accepts_only_access_cookie(self):
        """Require the access token in the configured browser cookie."""
        refresh = RefreshToken.for_user(self.account)
        token = str(refresh.access_token)
        for headers in ({}, {"HTTP_AUTHORIZATION": f"Bearer {token}"}):
            self.assertEqual(
                self.client.get(self.protected_url, **headers).status_code, 401
            )
        self.client.cookies["refresh_token"] = str(refresh)
        self.assertEqual(self.client.get(self.protected_url).status_code, 401)
        for invalid in ("invalid-token", str(refresh)):
            self.client.cookies["access_token"] = invalid
            self.assertEqual(self.client.get(self.protected_url).status_code, 401)
        self.client.cookies["access_token"] = token
        self.assertEqual(self.client.get(self.protected_url).status_code, 200)

    def test_existing_access_cookie_is_rejected_after_account_deactivation(self):
        """Block protected access after disabling the account."""
        self.client.cookies["access_token"] = str(AccessToken.for_user(self.account))
        self.account.is_active = False
        self.account.save(update_fields=["is_active"])
        self.assertEqual(self.client.get(self.protected_url).status_code, 401)

    def assert_invalid_refresh(self, response):
        """Check the unauthorized refresh response and absent new cookie."""
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.data, {"detail": "Invalid or expired refresh token."})
        self.assertIn("no-store", response.headers["Cache-Control"])
        self.assertFalse(response.cookies)
