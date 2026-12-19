"""Verify registration, origin checks and activation delivery through the API."""

from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
from uuid import UUID

import django_rq
from django.core import mail
from django.db import IntegrityError
from django.test import override_settings
from django.urls import reverse
from redis.exceptions import ConnectionError as RedisConnectionError
from rest_framework.test import APITransactionTestCase

from auth_app.models import User
from auth_app.services.emails import enqueue_activation_email
from auth_app.tokens import make_activation_token

ORIGIN = "http://127.0.0.1:5500"
PASSWORD = "correct horse Flix 482"


@override_settings(CORS_ALLOWED_ORIGINS=[ORIGIN])
class RegistrationTests(APITransactionTestCase):
    """Check account creation and the activation queue contract."""

    def setUp(self):
        """Prepare the registration route and a valid request body."""
        self.url = reverse("auth:register")
        self.payload = {
            "email": " Viewer@EXAMPLE.test ",
            "password": PASSWORD,
            "confirmed_password": PASSWORD,
        }

    def register(self, payload=None):
        """Send a registration body from the trusted origin."""
        data = self.payload if payload is None else payload
        return self.client.post(self.url, data, format="json", HTTP_ORIGIN=ORIGIN)

    def test_registration_queues_the_same_token_that_activates_the_account(self):
        """Use the same activation token in the response and queued mail."""
        queue = django_rq.get_queue("default")
        previous_ids = set(queue.job_ids)
        response = self.register()
        job_ids = set(queue.job_ids) - previous_ids
        jobs = [queue.fetch_job(job_id) for job_id in job_ids]
        for job in jobs:
            self.addCleanup(job.delete)
        self.assertEqual(response.status_code, 201)
        user = User.objects.get(email="viewer@example.test")
        token = response.data["token"]
        self.assertEqual(
            response.data,
            {"user": {"id": user.pk, "email": user.email}, "token": token},
        )
        self.assertFalse(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertTrue(user.check_password(PASSWORD))
        self.assertFalse(response.cookies)
        self.assertIn("no-store", response["Cache-Control"])
        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0].args, (user.pk, token))
        self.assertEqual(jobs[0].perform(), 1)
        mail_link = next(
            line for line in mail.outbox[0].body.splitlines() if line.startswith("http")
        )
        link = urlsplit(mail_link)
        self.assertEqual(link.path, "/pages/auth/activate.html")
        params = parse_qs(link.query)
        self.assertEqual(params["token"], [token])
        activation = self.client.get(
            reverse("auth:activate", args=(params["uid"][0], token))
        )
        self.assertEqual(activation.status_code, 200)
        user.refresh_from_db()
        self.assertTrue(user.is_active)

    def test_invalid_inputs_are_generic_and_never_queued(self):
        """Return a general error and avoid jobs for invalid registration."""
        with patch(
            "auth_app.services.registration.enqueue_activation_email"
        ) as enqueue:
            for changes in (
                {"email": "invalid"},
                {"email": ""},
                {"email": None},
                {"password": None},
                {"confirmed_password": "different password"},
                {"password": "short", "confirmed_password": "short"},
                {"password": "password123", "confirmed_password": "password123"},
                {"password": "123456789012", "confirmed_password": "123456789012"},
                {"password": -123456789, "confirmed_password": -123456789},
            ):
                with self.subTest(changes=changes):
                    response = self.register({**self.payload, **changes})
                    self.assertEqual(response.status_code, 400)
                    self.assertEqual(
                        response.data, {"detail": "Invalid registration data."}
                    )
            response = self.register({"email": "viewer@example.test"})
            self.assertEqual(response.status_code, 400)
            enqueue.assert_not_called()
        self.assertFalse(User.objects.exists())

    def test_duplicate_address_keeps_original_account_and_does_not_enqueue(self):
        """Keep the existing account and avoid duplicate delivery work."""
        existing = User.objects.create_user(
            email="Viewer@example.test", password=PASSWORD, is_active=False
        )
        with patch(
            "auth_app.services.registration.enqueue_activation_email"
        ) as enqueue:
            response = self.register()
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data, {"detail": "Invalid registration data."})
        self.assertEqual(list(User.objects.values_list("pk", flat=True)), [existing.pk])
        enqueue.assert_not_called()

    def test_unrelated_integrity_error_rolls_back_without_queueing(self):
        """Roll back database errors without scheduling an activation job."""
        username = UUID("a87a93c5-d369-46c1-8c48-6d732305883d")
        User.objects.create_user(username=username.hex, email="existing@example.test")
        with (
            patch("auth_app.managers.uuid4", return_value=username),
            patch("auth_app.services.registration.enqueue_activation_email") as enqueue,
            self.assertRaises(IntegrityError),
        ):
            self.register()
        enqueue.assert_not_called()
        self.assertFalse(User.objects.filter(email="viewer@example.test").exists())

    def test_disallowed_origins_are_rejected_before_registration(self):
        """Reject untrusted requests before they can create accounts."""
        for headers in (
            {},
            {"HTTP_ORIGIN": "null"},
            {"HTTP_ORIGIN": "http://localhost:5500"},
        ):
            with self.subTest(headers=headers):
                response = self.client.post(
                    self.url, self.payload, format="json", **headers
                )
                self.assertEqual(response.status_code, 403)
        self.assertFalse(User.objects.exists())

    @override_settings(CORS_ALLOWED_ORIGINS=[ORIGIN, "null"])
    def test_null_origin_is_rejected_even_when_listed(self):
        """Reject null origins regardless of the configured allowlist."""
        response = self.client.post(
            self.url, self.payload, format="json", HTTP_ORIGIN="null"
        )
        self.assertEqual(response.status_code, 403)

    def test_options_works_for_the_configured_origin(self):
        """Allow preflight from the course frontend without registration."""
        response = self.client.options(
            self.url, HTTP_ORIGIN=ORIGIN, HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Access-Control-Allow-Origin"], ORIGIN)
        self.assertEqual(self.client.options(self.url).status_code, 200)
        self.assertFalse(User.objects.exists())

    def test_queue_outage_returns_503_and_retains_recoverable_inactive_account(self):
        """Keep the inactive account recoverable when enqueueing fails."""
        with (
            patch(
                "django_rq.queues.DjangoRQ.original_enqueue_call",
                side_effect=RedisConnectionError("private Redis detail"),
            ),
            self.assertLogs("auth_app.services.registration", "ERROR") as log,
        ):
            response = self.register()
        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.data, {"detail": "Activation email could not be queued."}
        )
        user = User.objects.get(email="viewer@example.test")
        self.assertFalse(user.is_active)
        self.assertIn(f"account {user.pk}", log.output[0])
        self.assertNotIn(user.email, log.output[0])
        self.assertNotIn("private Redis detail", log.output[0])
        self.assertEqual(self.register().status_code, 400)
        self.assertEqual(User.objects.count(), 1)

        job = enqueue_activation_email(user.pk, make_activation_token(user))
        self.addCleanup(job.delete)
        self.assertEqual(job.perform(), 1)
        self.assertEqual(mail.outbox[0].to, [user.email])

    def test_malformed_json_does_not_disclose_parser_details(self):
        """Use the same registration error for malformed JSON."""
        response = self.client.post(
            self.url, "{!", content_type="application/json", HTTP_ORIGIN=ORIGIN
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data, {"detail": "Invalid registration data."})
        self.assertFalse(User.objects.exists())

    def test_registration_requires_a_json_object(self):
        """Reject array and scalar request bodies before registration."""
        for body in (["viewer@example.test", PASSWORD, PASSWORD], "register"):
            with self.subTest(body=body):
                response = self.register(body)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(
                    response.data, {"detail": "Invalid registration data."}
                )
        self.assertFalse(User.objects.exists())
