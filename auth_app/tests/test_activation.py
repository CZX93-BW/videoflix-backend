"""Verify activation links, API responses and concurrent account activation."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import patch

from django.core import signing
from django.db import connections
from django.test import TransactionTestCase, override_settings
from django.utils.http import urlsafe_base64_encode
from rest_framework.test import APIClient, APITestCase

from auth_app.models import User
from auth_app.tokens import make_activation_token


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class ActivationTests(APITestCase):
    """Check account activation, link lifetime and single-use behavior."""

    @classmethod
    def setUpTestData(cls):
        """Create the inactive account used by the activation checks."""
        cls.user = User.objects.create_user(
            email="activate@example.test", password="activation-test", is_active=False
        )
        cls.other_user = User.objects.create_user(
            email="other@example.test", password="other-test", is_active=False
        )

    def activation_url(self, uid=None, token=None):
        """Build an activation URL with optional link overrides."""
        if uid is None:
            uid = urlsafe_base64_encode(str(self.user.pk).encode())
        if token is None:
            token = make_activation_token(self.user)
        return f"/api/activate/{uid}/{token}/"

    def assert_rejected(self, response):
        """Check the common invalid-link response and inactive account."""
        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json(), {"detail": "Invalid or expired activation link."}
        )
        self.assertIn("no-store", response["Cache-Control"])
        self.assertFalse(response.cookies)

    def test_valid_link_activates_without_login_or_privilege_changes(self):
        """Activate the account without issuing cookies or changing its role."""
        password_hash = self.user.password

        response = self.client.get(self.activation_url())

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(), {"message": "Account successfully activated."}
        )
        self.assertIn("no-store", response["Cache-Control"])
        self.assertFalse(response.cookies)
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_active)
        self.assertFalse(self.user.is_staff)
        self.assertFalse(self.user.is_superuser)
        self.assertEqual(self.user.password, password_hash)

    def test_invalid_or_unknown_uid_returns_the_same_error(self):
        """Keep malformed and unknown account identifiers indistinguishable."""
        invalid_uids = ["!", "a"] + [
            urlsafe_base64_encode(value)
            for value in (b"not-a-number", b"\xff", b"999999", b"9" * 40)
        ]
        for uid in invalid_uids:
            with self.subTest(uid=uid):
                self.assert_rejected(self.client.get(self.activation_url(uid=uid)))
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)

    def test_malformed_or_tampered_token_does_not_activate(self):
        """Reject invalid signatures and keep the account inactive."""
        token = make_activation_token(self.user)
        replacement = "a" if token[-1] != "a" else "b"
        for invalid_token in ("invalid", token[:-1] + replacement):
            with self.subTest(token=invalid_token):
                self.assert_rejected(
                    self.client.get(self.activation_url(token=invalid_token))
                )
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)

    def test_token_from_another_signing_purpose_is_rejected(self):
        """Reject tokens issued for a purpose other than activation."""
        token = signing.dumps(
            {"id": self.user.pk, "email": self.user.email}, salt="password-reset"
        )

        self.assert_rejected(self.client.get(self.activation_url(token=token)))
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)

    def test_token_for_another_account_is_rejected(self):
        """Reject a valid activation token for a different account."""
        token = make_activation_token(self.other_user)

        self.assert_rejected(self.client.get(self.activation_url(token=token)))
        self.user.refresh_from_db()
        self.other_user.refresh_from_db()
        self.assertFalse(self.user.is_active)
        self.assertFalse(self.other_user.is_active)

    def test_changed_email_invalidates_the_link(self):
        """Invalidate an activation link when its account email changes."""
        url = self.activation_url()
        self.user.email = "changed@example.test"
        self.user.save(update_fields=["email"])

        self.assert_rejected(self.client.get(url))
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)

    def test_link_cannot_be_used_twice(self):
        """Reject a previously used activation link."""
        url = self.activation_url()

        self.assertEqual(self.client.get(url).status_code, 200)
        self.assert_rejected(self.client.get(url))
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_active)

    def test_active_account_cannot_be_activated_with_a_new_token(self):
        """Keep an already active account outside the activation flow."""
        self.user.is_active = True
        self.user.save(update_fields=["is_active"])

        self.assert_rejected(self.client.get(self.activation_url()))

    @override_settings(PASSWORD_RESET_TIMEOUT=1)
    def test_link_remains_valid_at_24_hours_independent_of_reset_timeout(self):
        """Keep activation valid at 24 hours regardless of reset settings."""
        with patch("django.core.signing.time.time", return_value=1000):
            url = self.activation_url()
        with patch("django.core.signing.time.time", return_value=87400):
            response = self.client.get(url)

        self.assertEqual(response.status_code, 200)

    def test_link_expires_after_24_hours(self):
        """Reject activation after its 24-hour validity window."""
        with patch("django.core.signing.time.time", return_value=1000):
            url = self.activation_url()
        with patch("django.core.signing.time.time", return_value=87401):
            response = self.client.get(url)

        self.assert_rejected(response)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)

    def test_head_post_and_options_do_not_activate(self):
        """Keep account state unchanged on HEAD, POST and OPTIONS."""
        url = self.activation_url()
        for method, expected_status in (("head", 405), ("post", 405), ("options", 200)):
            with self.subTest(method=method):
                response = getattr(self.client, method)(url)
                self.assertEqual(response.status_code, expected_status)
                self.user.refresh_from_db()
                self.assertFalse(self.user.is_active)


class ConcurrentActivationTests(TransactionTestCase):
    """Check concurrent use of the same activation link."""

    def test_parallel_requests_activate_the_account_only_once(self):
        """Allow precisely one successful response for two parallel requests."""
        user = User.objects.create_user(email="parallel@example.test", is_active=False)
        uid = urlsafe_base64_encode(str(user.pk).encode())
        url = f"/api/activate/{uid}/{make_activation_token(user)}/"
        ready = Barrier(2, timeout=10)

        def activate():
            """Wait for the other request and activate with a separate client."""
            try:
                ready.wait()
                return APIClient().get(url).status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as executor:
            requests = [executor.submit(activate) for _ in range(2)]
            statuses = sorted(request.result(timeout=15) for request in requests)

        self.assertEqual(statuses, [200, 400])
        user.refresh_from_db()
        self.assertTrue(user.is_active)
