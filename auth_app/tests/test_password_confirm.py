"""Verify one-time password changes through the course reset endpoint."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from threading import Barrier
from unittest.mock import patch

from django.contrib.auth.tokens import default_token_generator
from django.db import connections
from django.test import TransactionTestCase, override_settings
from django.urls import reverse
from django.utils.http import urlsafe_base64_encode
from rest_framework.test import APIClient, APITestCase

from auth_app.models import User
from auth_app.tokens import make_activation_token, password_reset_token

ORIGIN = "http://127.0.0.1:5500"
OLD_PASSWORD = "Initial chorus 39"
NEW_PASSWORD = "A fresh clip password 42"
TEST_HASHER = "django.contrib.auth.hashers.MD5PasswordHasher"


def confirm_url(user, token=None, uid=None):
    """Build a password confirmation URL with optional link overrides."""
    if uid is None:
        uid = urlsafe_base64_encode(str(user.pk).encode())
    if token is None:
        token = password_reset_token.make_token(user)
    return reverse("auth:password-confirm", args=[uid, token])


def matching_passwords(password=NEW_PASSWORD):
    """Build the matching password and confirmation fields."""
    return {"new_password": password, "confirm_password": password}


@override_settings(CORS_ALLOWED_ORIGINS=[ORIGIN], PASSWORD_HASHERS=[TEST_HASHER])
class PasswordConfirmTests(APITestCase):
    """Check one-time password changes and API session invalidation."""

    @classmethod
    def setUpTestData(cls):
        """Create the reset account and a second account for comparison."""
        cls.user = User.objects.create_user(
            email="viewer@example.test", password=OLD_PASSWORD
        )
        cls.other_user = User.objects.create_user(
            email="other@example.test", password=OLD_PASSWORD
        )

    def confirm(self, url=None, body=None, origin=ORIGIN):
        """Submit password confirmation with optional URL, body and origin."""
        return self.client.post(
            url or confirm_url(self.user),
            matching_passwords() if body is None else body,
            format="json",
            HTTP_ORIGIN=origin,
        )

    def assert_rejected(self, response):
        """Check the shared invalid-reset response and absent cookies."""
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {"detail": "Invalid reset link or password."})
        self.assertIn("no-store", response.headers["Cache-Control"])
        self.assertFalse(response.cookies)

    def test_password_change_consumes_link_and_accepts_only_the_new_password(self):
        """Consume the link and require the new password for login."""
        url = confirm_url(self.user)
        original_hash = self.user.password
        response = self.confirm(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(), {"detail": "Your Password has been successfully reset."}
        )
        self.assertIn("no-store", response.headers["Cache-Control"])
        self.assertFalse(response.cookies)
        self.user.refresh_from_db()
        self.assertNotEqual(self.user.password, original_hash)
        self.assertNotEqual(self.user.password, NEW_PASSWORD)
        self.assertFalse(self.user.check_password(OLD_PASSWORD))
        self.assertTrue(self.user.check_password(NEW_PASSWORD))
        self.assertTrue(self.user.is_active)
        self.assertFalse(self.user.is_staff)
        self.assert_rejected(self.confirm(url))
        for password, status in ((OLD_PASSWORD, 401), (NEW_PASSWORD, 200)):
            login = self.client.post(
                reverse("auth:login"),
                {"email": self.user.email, "password": password},
                format="json",
                HTTP_ORIGIN=ORIGIN,
            )
            self.assertEqual(login.status_code, status)

    def test_password_change_ends_existing_api_session(self):
        """Reject both API tokens issued before the password change."""
        login = self.client.post(
            reverse("auth:login"),
            {"email": self.user.email, "password": OLD_PASSWORD},
            format="json",
            HTTP_ORIGIN=ORIGIN,
        )
        self.assertEqual(login.status_code, 200)
        self.assertEqual(self.client.get(reverse("video:video-list")).status_code, 200)
        self.assertEqual(self.confirm().status_code, 200)
        self.assertEqual(self.client.get(reverse("video:video-list")).status_code, 401)
        refresh = self.client.post(reverse("auth:token-refresh"), HTTP_ORIGIN=ORIGIN)
        self.assertEqual(refresh.status_code, 401)

    def test_reset_expires_after_one_hour(self):
        """Require confirmation within the one-hour reset window."""
        issued = datetime(2026, 12, 12, 9)
        with patch.object(password_reset_token, "_now", return_value=issued):
            url = confirm_url(self.user)
        with patch.object(
            password_reset_token, "_now", return_value=issued + timedelta(seconds=3601)
        ):
            self.assert_rejected(self.confirm(url))
        with patch.object(
            password_reset_token, "_now", return_value=issued + timedelta(hours=1)
        ):
            self.assertEqual(self.confirm(url).status_code, 200)

    def test_invalid_or_unknown_uid_returns_generic_error(self):
        """Use the same reset error for invalid and unknown account IDs."""
        cases = (
            "!",
            "a",
            urlsafe_base64_encode(b"not-a-number"),
            urlsafe_base64_encode(b"9" * 40),
        )
        for uid in cases:
            with self.subTest(uid=uid):
                self.assert_rejected(self.confirm(confirm_url(self.user, uid=uid)))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(OLD_PASSWORD))

    def test_wrong_user_tampered_and_other_purpose_tokens_are_rejected(self):
        """Check that confirmation requires a valid reset token for this user."""
        valid = password_reset_token.make_token(self.user)
        replacement = "a" if valid[-1] != "a" else "b"
        cases = {
            "invalid": "invalid",
            "tampered": valid[:-1] + replacement,
            "other user": password_reset_token.make_token(self.other_user),
            "account activation": make_activation_token(self.user),
            "Django default": default_token_generator.make_token(self.user),
        }
        for kind, token in cases.items():
            with self.subTest(kind=kind):
                self.assert_rejected(self.confirm(confirm_url(self.user, token=token)))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(OLD_PASSWORD))

    def test_deactivated_account_and_unusable_password_are_rejected(self):
        """Restrict password reset to active accounts with usable passwords."""
        url = confirm_url(self.user)
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])
        self.assert_rejected(self.confirm(url))
        self.user.is_active = True
        self.user.set_unusable_password()
        self.user.save(update_fields=["is_active", "password"])
        self.assert_rejected(self.confirm())
        self.user.refresh_from_db()
        self.assertFalse(self.user.has_usable_password())

    def test_email_change_invalidates_the_link(self):
        """Reject a reset link once its account email changes."""
        url = confirm_url(self.user)
        self.user.email = "changed@example.test"
        self.user.save(update_fields=["email"])
        self.assert_rejected(self.confirm(url))

    def test_invalid_password_inputs_do_not_consume_the_link(self):
        """Let the user retry with valid input after a validation error."""
        url = confirm_url(self.user)
        cases = (
            {},
            {"new_password": NEW_PASSWORD, "confirm_password": "different"},
            matching_passwords("short"),
            matching_passwords("password123"),
            matching_passwords(self.user.email),
            matching_passwords(12345678),
        )
        for body in cases:
            with self.subTest(body=body):
                self.assert_rejected(self.confirm(url, body=body))
        malformed = self.client.post(
            url, "{", content_type="application/json", HTTP_ORIGIN=ORIGIN
        )
        self.assert_rejected(malformed)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(OLD_PASSWORD))
        self.assertEqual(self.confirm(url).status_code, 200)

    def test_origin_guard_and_preflight(self):
        """Enforce trusted confirmation requests and allow valid preflight."""
        url = confirm_url(self.user)
        for origin in ("", "null", "http://localhost:5500"):
            with self.subTest(origin=origin):
                self.assertEqual(self.confirm(url, origin=origin).status_code, 403)
        response = self.client.options(
            url, HTTP_ORIGIN=ORIGIN, HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["Access-Control-Allow-Origin"], ORIGIN)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(OLD_PASSWORD))


@override_settings(CORS_ALLOWED_ORIGINS=[ORIGIN], PASSWORD_HASHERS=[TEST_HASHER])
class ConcurrentPasswordConfirmTests(TransactionTestCase):
    """Check concurrent confirmation of the same reset link."""

    def test_only_one_parallel_request_consumes_the_link(self):
        """Accept just one password change when two requests use one link."""
        user = User.objects.create_user(
            email="viewer@example.test", password=OLD_PASSWORD
        )
        url = confirm_url(user)
        barrier = Barrier(2)
        candidates = (NEW_PASSWORD, "Another version 73")

        def confirm(password):
            """Submit one candidate password using a separate database connection."""
            try:
                barrier.wait(timeout=10)
                response = APIClient().post(
                    url,
                    matching_passwords(password),
                    format="json",
                    HTTP_ORIGIN=ORIGIN,
                )
                return response.status_code, password
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = dict(pool.map(confirm, candidates))
        self.assertEqual(set(outcomes), {200, 400})
        user.refresh_from_db()
        self.assertTrue(user.check_password(outcomes[200]))
