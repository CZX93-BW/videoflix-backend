"""Check activation messages, stale jobs and delivery failures."""

from html import unescape
from smtplib import (
    SMTPException,
    SMTPRecipientsRefused,
    SMTPResponseException,
    SMTPServerDisconnected,
)
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from django.core import mail
from django.db import transaction
from django.test import TestCase, override_settings
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from redis.exceptions import ConnectionError as RedisConnectionError
from rq import Retry

from auth_app.models import User
from auth_app.services.emails import activation_url, enqueue_activation_email
from auth_app.tasks import send_activation_email
from auth_app.tokens import make_activation_token


@override_settings(
    FRONTEND_BASE_URL="https://frontend.example.test/",
    DEFAULT_FROM_EMAIL="sender@example.test",
)
class ActivationEmailTests(TestCase):
    """Check how activation messages are rendered, queued and delivered."""

    def setUp(self):
        """Prepare an inactive account and its activation token."""
        self.user = User.objects.create_user(
            email="recipient@example.test", password="Test-password-42", is_active=False
        )
        self.token = make_activation_token(self.user)

    def test_frontend_link_preserves_uid_and_token(self):
        """Keep both link parameters when building the frontend URL."""
        token = "a+b/c?x=1&y=two words"
        url = urlsplit(activation_url(self.user, token))
        self.assertEqual(
            (url.scheme, url.netloc, url.path),
            ("https", "frontend.example.test", "/pages/auth/activate.html"),
        )
        self.assertEqual(
            parse_qs(url.query),
            {
                "uid": [urlsafe_base64_encode(force_bytes(self.user.pk))],
                "token": [token],
            },
        )

    def test_message_contains_text_html_logo_and_identical_link(self):
        """Include the same URL in both message parts and embed the logo."""
        self.assertEqual(send_activation_email(self.user.pk, self.token), 1)
        message = mail.outbox[0]
        self.assertEqual(message.to, [self.user.email])
        self.assertEqual(message.from_email, "sender@example.test")
        self.assertEqual(message.subject, "Confirm your email")
        self.assertIn("Dear Videoflix user,", message.body)
        link = activation_url(self.user, self.token)
        self.assertIn(link, message.body)
        html, mimetype = message.alternatives[0]
        self.assertEqual(mimetype, "text/html")
        self.assertIn(f'href="{link}"', unescape(html))
        self.assertIn("Activate account", html)
        parts = list(message.message().walk())
        self.assertIn("multipart/related", [part.get_content_type() for part in parts])
        logo = next(part for part in parts if part.get_content_type() == "image/png")
        self.assertEqual(logo["Content-ID"], "<videoflix-logo>")
        self.assertTrue(logo.get_payload(decode=True).startswith(b"\x89PNG"))
        self.assertFalse(self.user.is_active)

    def test_html_escapes_display_name(self):
        """Escape the account display name in the HTML message."""
        self.user.first_name = '<script>alert("test")</script>'
        self.user.save(update_fields=["first_name"])
        send_activation_email(self.user.pk, self.token)
        self.assertIn(self.user.first_name, mail.outbox[0].body)
        self.assertIn("&lt;script&gt;", mail.outbox[0].alternatives[0].content)
        self.assertNotIn("<script>", mail.outbox[0].alternatives[0].content)

    def test_deleted_account_is_skipped(self):
        """Skip mail delivery when the account no longer exists."""
        account_id = self.user.pk
        self.user.delete()
        self.assertEqual(send_activation_email(account_id, self.token), 0)
        self.assertEqual(len(mail.outbox), 0)

    def test_active_account_is_skipped(self):
        """Skip delivery when the account is already active."""
        self.user.is_active = True
        self.user.save(update_fields=["is_active"])
        self.assertEqual(send_activation_email(self.user.pk, self.token), 0)
        self.assertEqual(len(mail.outbox), 0)

    def test_changed_email_is_skipped(self):
        """Skip the queued link when the email has changed."""
        self.user.email = "changed@example.test"
        self.user.save(update_fields=["email"])
        self.assertEqual(send_activation_email(self.user.pk, self.token), 0)
        self.assertEqual(len(mail.outbox), 0)

    def test_invalid_and_expired_tokens_are_skipped(self):
        """Skip delivery for invalid or expired activation tokens."""
        self.assertEqual(send_activation_email(self.user.pk, "invalid"), 0)
        with patch("django.core.signing.time.time", return_value=1):
            expired = make_activation_token(self.user)
        self.assertEqual(send_activation_email(self.user.pk, expired), 0)
        self.assertEqual(len(mail.outbox), 0)

    def test_temporary_delivery_errors_request_three_immediate_retries(self):
        """Request three immediate retries for temporary mail failures."""
        errors = [
            TimeoutError("private"),
            ConnectionError("private"),
            SMTPServerDisconnected("private"),
            SMTPResponseException(450, b"private"),
            SMTPRecipientsRefused({self.user.email: (450, b"private")}),
        ]
        for error in errors:
            with (
                self.subTest(error=type(error).__name__),
                patch(
                    "django.core.mail.EmailMultiAlternatives.send", side_effect=error
                ),
            ):
                result = send_activation_email(self.user.pk, self.token)
                self.assertIsInstance(result, Retry)
                self.assertEqual(result.max, 3)
                self.assertEqual(result.intervals, [0])

    def test_permanent_delivery_errors_fail_without_sensitive_details(self):
        """Report permanent delivery failures with a sanitized message."""
        errors = [
            SMTPResponseException(550, b"private"),
            SMTPRecipientsRefused({self.user.email: (550, b"private")}),
            SMTPException("private"),
        ]
        for error in errors:
            with (
                self.subTest(error=type(error).__name__),
                patch(
                    "django.core.mail.EmailMultiAlternatives.send", side_effect=error
                ),
            ):
                with self.assertRaisesMessage(
                    RuntimeError, "Activation email delivery failed."
                ) as caught:
                    send_activation_email(self.user.pk, self.token)
                self.assertNotIn("private", str(caught.exception))
                self.assertTrue(caught.exception.__suppress_context__)

    def test_zero_sent_messages_is_a_failure(self):
        """Treat a backend reporting zero deliveries as a failure."""
        with patch("django.core.mail.EmailMultiAlternatives.send", return_value=0):
            with self.assertRaisesMessage(
                RuntimeError, "Activation email delivery failed."
            ):
                send_activation_email(self.user.pk, self.token)

    def test_enqueue_waits_for_commit_and_retains_original_token(self):
        """Queue the original token only after the account commit."""
        with patch("django_rq.queues.DjangoRQ.original_enqueue_call") as enqueue:
            with self.captureOnCommitCallbacks(execute=True):
                enqueue_activation_email(self.user.pk, self.token)
                enqueue.assert_not_called()
            self.assertEqual(enqueue.call_count, 1)
            kwargs = enqueue.call_args.kwargs
            self.assertEqual(kwargs["args"], (self.user.pk, self.token))
            self.assertEqual(kwargs["description"], "Send activation email")
            self.assertNotIn(self.token, kwargs["description"])

    def test_rollback_discards_email_job(self):
        """Discard the pending activation job when the transaction fails."""
        with patch("django_rq.queues.DjangoRQ.original_enqueue_call") as enqueue:
            with self.captureOnCommitCallbacks(execute=True):
                try:
                    with transaction.atomic():
                        enqueue_activation_email(self.user.pk, self.token)
                        raise ValueError("rollback")
                except ValueError:
                    pass
            enqueue.assert_not_called()

    def test_enqueue_failure_is_visible_to_caller(self):
        """Propagate queue failure so the caller can report it."""
        with patch(
            "django_rq.queues.DjangoRQ.original_enqueue_call",
            side_effect=RedisConnectionError,
        ):
            with (
                self.assertRaises(RedisConnectionError),
                self.captureOnCommitCallbacks(execute=True),
            ):
                enqueue_activation_email(self.user.pk, self.token)
