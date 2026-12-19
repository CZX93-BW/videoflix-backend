"""Verify the login contract and JWT cookie behavior."""

from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from auth_app.models import User

ORIGIN = "http://127.0.0.1:5500"
PASSWORD = " signed-in with a space 42 "


@override_settings(CORS_ALLOWED_ORIGINS=[ORIGIN], AUTH_COOKIE_SECURE=False)
class LoginTests(APITestCase):
    """Check login responses, authentication cookies and origin handling."""

    @classmethod
    def setUpTestData(cls):
        """Create the active account shared by the login checks."""
        cls.account = User.objects.create_user(
            username="internal-viewer", email="viewer@example.test", password=PASSWORD
        )

    def setUp(self):
        """Resolve the login route for the API client."""
        self.url = reverse("auth:login")

    def login(self, email=" Viewer@Example.TEST ", password=PASSWORD):
        """Submit credentials with the configured frontend origin."""
        data = {"email": email, "password": password}
        return self.client.post(self.url, data, format="json", HTTP_ORIGIN=ORIGIN)

    def test_login_returns_the_email_and_sets_valid_jwt_cookies(self):
        """Return the email as username and issue both JWT cookies."""
        response = self.login()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data,
            {
                "detail": "Login successful",
                "user": {"id": self.account.pk, "username": self.account.email},
            },
        )
        self.assertIn("no-store", response.headers["Cache-Control"])
        cases = (
            ("access_token", AccessToken, 30 * 60),
            ("refresh_token", RefreshToken, 7 * 24 * 60 * 60),
        )
        self.assertEqual(set(response.cookies), {name for name, _, _ in cases})
        for name, token_class, lifetime in cases:
            with self.subTest(cookie=name):
                cookie = response.cookies[name]
                token = token_class(cookie.value)
                self.assertEqual(token["user_id"], str(self.account.pk))
                self.assertEqual(token["exp"] - token["iat"], lifetime)
                self.assertTrue(cookie["httponly"])
                self.assertFalse(cookie["secure"])
                self.assertEqual(cookie["samesite"], "Lax")
                self.assertEqual(cookie["path"], "/api/")
                self.assertEqual(cookie["domain"], "")
                self.assertEqual(int(cookie["max-age"]), lifetime)
        refresh = RefreshToken(response.cookies["refresh_token"].value)
        self.assertTrue(
            OutstandingToken.objects.filter(
                user=self.account, jti=refresh["jti"]
            ).exists()
        )

    @override_settings(AUTH_COOKIE_SECURE=True)
    def test_secure_configuration_marks_both_cookies_secure(self):
        """Apply the Secure attribute to both cookies when configured."""
        response = self.login()
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.cookies["access_token"]["secure"])
        self.assertTrue(response.cookies["refresh_token"]["secure"])

    def test_login_matches_existing_accounts_with_mixed_case_email(self):
        """Find the account regardless of letter case in the email address."""
        User.objects.filter(pk=self.account.pk).update(email="Viewer@Example.TEST")
        response = self.login(email="viewer@example.test")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["user"]["id"], self.account.pk)

    def test_wrong_password_unknown_email_and_inactive_user_return_the_same_error(self):
        """Keep failed credentials and ineligible accounts indistinguishable."""
        for email, password in (
            (self.account.email, "wrong password"),
            ("unknown@example.test", PASSWORD),
            (self.account.email, PASSWORD.strip()),
        ):
            with self.subTest(email=email, exact_password=password == PASSWORD):
                self.assert_failed_login(self.login(email, password))
        self.account.is_active = False
        self.account.save(update_fields=["is_active"])
        self.assert_failed_login(self.login())
        self.assertFalse(OutstandingToken.objects.exists())

    def test_non_text_missing_and_malformed_credentials_fail_without_tokens(self):
        """Refuse invalid login input without creating authentication cookies."""
        for body in (
            {"email": self.account.email},
            {"email": self.account.email, "password": 1234},
        ):
            with self.subTest(body=body):
                self.assert_failed_login(
                    self.client.post(self.url, body, format="json", HTTP_ORIGIN=ORIGIN)
                )
        self.assert_failed_login(
            self.client.post(
                self.url, "{!", content_type="application/json", HTTP_ORIGIN=ORIGIN
            )
        )
        self.assertFalse(OutstandingToken.objects.exists())

    def test_missing_null_and_wrong_origins_are_rejected(self):
        """Enforce the configured origin before checking login credentials."""
        body = {"email": self.account.email, "password": PASSWORD}
        for headers in (
            {},
            {"HTTP_ORIGIN": "null"},
            {"HTTP_ORIGIN": "http://localhost:5500"},
        ):
            with self.subTest(headers=headers):
                response = self.client.post(self.url, body, format="json", **headers)
                self.assertEqual(response.status_code, 403)
                self.assertFalse(response.cookies)
        self.assertFalse(OutstandingToken.objects.exists())

    def test_allowed_frontend_can_preflight_and_receive_cookies(self):
        """Permit CORS preflight and credentialed login for the frontend."""
        preflight = self.client.options(
            self.url, HTTP_ORIGIN=ORIGIN, HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST"
        )
        self.assertEqual(preflight.status_code, 200)
        self.assertEqual(preflight.headers["Access-Control-Allow-Origin"], ORIGIN)
        self.assertEqual(preflight.headers["Access-Control-Allow-Credentials"], "true")
        response = self.login()
        self.assertEqual(response.headers["Access-Control-Allow-Origin"], ORIGIN)
        self.assertEqual(response.headers["Access-Control-Allow-Credentials"], "true")

    def assert_failed_login(self, response):
        """Check the generic unauthorized response and empty cookie result."""
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.data, {"detail": "Invalid email or password."})
        self.assertIn("no-store", response.headers["Cache-Control"])
        self.assertFalse(response.cookies)
