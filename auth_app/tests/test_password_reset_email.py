"""Verify the reset request, queue delivery and password change flow."""

from datetime import datetime
from html import escape
from smtplib import SMTPResponseException
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import django_rq
from django.core import mail
from django.test import override_settings
from django.urls import reverse
from redis.exceptions import ConnectionError as RedisConnectionError
from rest_framework.test import APITransactionTestCase
from rq import Retry

from auth_app.models import User
from auth_app.tasks import send_password_reset_email
from auth_app.tokens import password_reset_token

ORIGIN = "http://127.0.0.1:5500"
PASSWORD = "Test account password 42"
RESET_RESPONSE = {"detail": "An email has been sent to reset your password."}


@override_settings(
    CORS_ALLOWED_ORIGINS=[ORIGIN],
    FRONTEND_BASE_URL=f"{ORIGIN}/",
    PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"],
)
class PasswordResetEmailTests(APITransactionTestCase):
    """Check reset acknowledgement, message delivery and link handling."""

    def setUp(self):
        """Prepare account fixtures and resolve the reset route."""
        self.url = reverse("auth:password-reset")
        self.user = User.objects.create_user(
            email="Viewer@example.test", password=PASSWORD
        )
        self.token = password_reset_token.make_token(self.user)

    def request_reset(self, email):
        """Send a password reset request for the given address."""
        return self.client.post(
            self.url, {"email": email}, format="json", HTTP_ORIGIN=ORIGIN
        )

    def assert_reset_accepted(self, response):
        """Check the uniform success response for accepted requests."""
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), RESET_RESPONSE)
        self.assertIn("no-store", response.headers["Cache-Control"])
        self.assertFalse(response.cookies)

    def test_request_queues_the_email_and_its_link_changes_the_password_once(self):
        """Deliver a reset link that changes the password exactly once."""
        queue = django_rq.get_queue("default")
        previous_ids = set(queue.job_ids)
        response = self.request_reset(" Viewer@EXAMPLE.test ")
        jobs = [queue.fetch_job(job_id) for job_id in set(queue.job_ids) - previous_ids]
        for job in jobs:
            self.addCleanup(job.delete)
        self.assert_reset_accepted(response)
        self.assertEqual(len(jobs), 1)
        job = jobs[0]
        self.assertEqual(job.func_name, "auth_app.tasks.send_password_reset_email")
        user_id, token = job.args
        self.assertEqual(user_id, self.user.pk)
        self.assertEqual(job.description, "Send password reset email")
        self.assertEqual(job.perform(), 1)
        message = mail.outbox[0]
        self.assertEqual(message.to, [self.user.email])
        self.assertEqual(message.subject, "Reset your password")
        mail_url = next(
            line for line in message.body.splitlines() if line.startswith("http")
        )
        link = urlsplit(mail_url)
        self.assertEqual((link.scheme, link.netloc), ("http", "127.0.0.1:5500"))
        self.assertEqual(link.path, "/pages/auth/confirm_password.html")
        self.assertIn("one hour", message.body)
        html, mime_type = message.alternatives[0]
        self.assertEqual(mime_type, "text/html")
        self.assertIn(escape(mail_url), html)
        self.assertIn("one hour", html)
        self.assertIn("cid:videoflix-logo", html)
        self.assertEqual(message.attachments[0].get_content_type(), "image/png")
        self.assertEqual(message.attachments[0]["Content-ID"], "<videoflix-logo>")
        params = parse_qs(link.query)
        self.assertEqual(params["token"], [token])
        url = reverse("auth:password-confirm", args=[params["uid"][0], token])
        new_password = "A fresh clip password 42"
        data = {"new_password": new_password, "confirm_password": new_password}
        self.assertEqual(
            self.client.post(url, data, format="json", HTTP_ORIGIN=ORIGIN).status_code,
            200,
        )
        self.assertEqual(
            self.client.post(url, data, format="json", HTTP_ORIGIN=ORIGIN).status_code,
            400,
        )
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(new_password))

    def test_ineligible_addresses_receive_the_same_response_without_a_job(self):
        """Acknowledge ineligible addresses without scheduling email."""
        inactive = User.objects.create_user(
            email="inactive@example.test", password=PASSWORD, is_active=False
        )
        unusable = User.objects.create_user(email="unusable@example.test")
        with patch(
            "auth_app.services.password_reset.enqueue_password_reset_email"
        ) as enqueue:
            for email in ("absent@example.test", inactive.email, unusable.email):
                with self.subTest(email=email):
                    self.assert_reset_accepted(self.request_reset(email))
            enqueue.assert_not_called()
        self.assertFalse(mail.outbox)

    def test_invalid_input_returns_400_without_a_job(self):
        """Reject invalid input before attempting to queue mail."""
        with patch(
            "auth_app.services.password_reset.enqueue_password_reset_email"
        ) as enqueue:
            for data in ({}, {"email": 1}, {"email": "not-an-address"}):
                response = self.client.post(
                    self.url, data, format="json", HTTP_ORIGIN=ORIGIN
                )
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json(), {"detail": "Invalid email address."})
            invalid_json = self.client.post(
                self.url, "{!", content_type="application/json", HTTP_ORIGIN=ORIGIN
            )
            self.assertEqual(invalid_json.status_code, 400)
            enqueue.assert_not_called()

    def test_origin_guard_and_cors_preflight(self):
        """Require a trusted reset origin and allow a valid preflight."""
        with patch(
            "auth_app.services.password_reset.enqueue_password_reset_email"
        ) as enqueue:
            data = {"email": self.user.email}
            for headers in (
                {},
                {"HTTP_ORIGIN": "null"},
                {"HTTP_ORIGIN": "http://localhost:5500"},
            ):
                self.assertEqual(
                    self.client.post(
                        self.url, data, format="json", **headers
                    ).status_code,
                    403,
                )
            response = self.client.options(
                self.url, HTTP_ORIGIN=ORIGIN, HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST"
            )
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response["Access-Control-Allow-Origin"], ORIGIN)
            enqueue.assert_not_called()

    def test_queue_outage_keeps_the_public_response_generic(self):
        """Preserve the generic acknowledgement during a Redis outage."""
        with (
            patch(
                "django_rq.queues.DjangoRQ.original_enqueue_call",
                side_effect=RedisConnectionError("private Redis detail"),
            ),
            self.assertLogs("auth_app.services.password_reset", "ERROR") as log,
        ):
            self.assert_reset_accepted(self.request_reset(self.user.email))
            self.assert_reset_accepted(self.request_reset("absent@example.test"))
        self.assertEqual(len(log.output), 1)
        self.assertNotIn(self.user.email, log.output[0])
        self.assertNotIn("private Redis detail", log.output[0])
        self.assertFalse(mail.outbox)

    def test_worker_skips_stale_deleted_and_inactive_accounts(self):
        """Skip obsolete reset jobs and jobs for ineligible accounts."""
        with patch.object(
            password_reset_token, "_now", return_value=datetime(2026, 12, 12, 8)
        ):
            expired = password_reset_token.make_token(self.user)
        with patch.object(
            password_reset_token, "_now", return_value=datetime(2026, 12, 12, 10)
        ):
            self.assertEqual(send_password_reset_email(self.user.pk, expired), 0)
        self.user.email = "changed@example.test"
        self.user.save(update_fields=["email"])
        self.assertEqual(send_password_reset_email(self.user.pk, self.token), 0)
        token = password_reset_token.make_token(self.user)
        self.user.set_password("A changed password 61")
        self.user.save(update_fields=["password"])
        self.assertEqual(send_password_reset_email(self.user.pk, token), 0)
        token = password_reset_token.make_token(self.user)
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])
        self.assertEqual(send_password_reset_email(self.user.pk, token), 0)
        user_id = self.user.pk
        self.user.delete()
        self.assertEqual(send_password_reset_email(user_id, token), 0)
        self.assertFalse(mail.outbox)

    def test_reset_mail_retries_temporary_smtp_errors(self):
        """Request immediate retry after a transient SMTP error."""
        with patch(
            "django.core.mail.EmailMultiAlternatives.send",
            side_effect=SMTPResponseException(450, b"private details"),
        ):
            result = send_password_reset_email(self.user.pk, self.token)
        self.assertIsInstance(result, Retry)
        self.assertEqual(result.max, 3)

    def test_reset_mail_redacts_permanent_smtp_errors(self):
        """Keep private SMTP details out of permanent failure messages."""
        with (
            patch(
                "django.core.mail.EmailMultiAlternatives.send",
                side_effect=SMTPResponseException(550, b"private details"),
            ),
            self.assertRaisesMessage(
                RuntimeError, "Password reset email delivery failed."
            ) as raised,
        ):
            send_password_reset_email(self.user.pk, self.token)
        self.assertTrue(raised.exception.__suppress_context__)
        self.assertNotIn("private details", str(raised.exception))
