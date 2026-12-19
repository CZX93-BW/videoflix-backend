"""Exercise real Redis jobs and forked workers without sending external email."""

from smtplib import SMTPResponseException
from unittest.mock import patch
from uuid import uuid4

import django_rq
from django.conf import settings
from django.db import connections, transaction
from django.test import TransactionTestCase
from django_rq.queues import DjangoRQ
from rq import Worker
from rq.job import JobStatus

from auth_app.models import User
from auth_app.services.emails import enqueue_activation_email
from auth_app.tokens import make_activation_token


class ActivationWorkerTests(TransactionTestCase):
    """Verify activation mail with a real RQ worker and isolated Redis."""

    def setUp(self):
        """Prepare a fresh queue and account for each worker test."""
        self.user = User.objects.create_user(
            email="worker@example.test", password="Test-password-42", is_active=False
        )
        self.token = make_activation_token(self.user)
        self.queue = DjangoRQ(
            f"email-test-{uuid4().hex}",
            connection=django_rq.get_connection("default"),
            commit_mode="on_db_commit",
        )
        queue_settings = {self.queue.name: settings.RQ_QUEUES["default"]}
        configuration = patch.dict("django_rq.settings.QUEUES", queue_settings)
        configuration.start()
        self.addCleanup(configuration.stop)
        self.jobs = []
        self.queue_patch = patch("django_rq.get_queue", return_value=self.queue)
        self.queue_patch.start()
        self.addCleanup(self.queue_patch.stop)
        self.addCleanup(self.clean_queue)

    def clean_queue(self):
        """Remove queue data created by the current test."""
        for job in self.jobs:
            job.delete()
        self.queue.delete(delete_jobs=True)

    def run_worker(self):
        """Drain the activation queue with the configured RQ worker."""
        connections.close_all()
        worker = Worker([self.queue], connection=self.queue.connection)
        worker.work(burst=True, logging_level="CRITICAL")

    def enqueue(self):
        """Queue a valid activation message for the test account."""
        job = enqueue_activation_email(self.user.pk, self.token)
        self.jobs.append(job)
        return job

    def test_committed_job_delivers_with_a_real_worker(self):
        """Deliver mail from a job released by a committed transaction."""
        with transaction.atomic():
            enqueue_activation_email(self.user.pk, self.token)
            self.assertEqual(self.queue.count, 0)
        job = self.queue.jobs[0]
        self.jobs.append(job)
        self.assertEqual(job.args, (self.user.pk, self.token))
        self.run_worker()
        self.assertEqual(job.get_status(refresh=True), JobStatus.FINISHED)
        self.assertEqual(job.return_value(refresh=True), 1)
        self.assertFalse(User.objects.get(pk=self.user.pk).is_active)

    def test_temporary_failure_stops_after_three_retries(self):
        """Move the job to failed after all temporary retries are exhausted."""
        job = self.enqueue()
        with patch(
            "django.core.mail.EmailMultiAlternatives.send",
            side_effect=SMTPResponseException(450, b"private SMTP details"),
        ):
            self.run_worker()
        job.refresh()
        self.assertEqual(job.get_status(), JobStatus.FAILED)
        self.assertEqual(job.number_of_retries, 3)
        self.assertIn(job.id, self.queue.failed_job_registry.get_job_ids())
        self.assertEqual(self.queue.count, 0)
        self.assertNotIn("private SMTP details", job.exc_info or "")

    def test_permanent_failure_is_not_retried(self):
        """Mark a permanent mail error as failed on the first attempt."""
        job = self.enqueue()
        with patch(
            "django.core.mail.EmailMultiAlternatives.send",
            side_effect=SMTPResponseException(550, b"private SMTP details"),
        ):
            self.run_worker()
        job.refresh()
        self.assertEqual(job.get_status(), JobStatus.FAILED)
        self.assertFalse(job.number_of_retries)
        self.assertIn("Activation email delivery failed.", job.exc_info)
        self.assertNotIn("private SMTP details", job.exc_info)
        self.assertNotIn(self.token, job.exc_info)
        self.assertEqual(self.queue.count, 0)

    def test_account_activated_before_worker_run_is_skipped(self):
        """Skip delivery when the account becomes active before the job runs."""
        job = self.enqueue()
        self.user.is_active = True
        self.user.save(update_fields=["is_active"])
        self.run_worker()
        self.assertEqual(job.get_status(refresh=True), JobStatus.FINISHED)
        self.assertEqual(job.return_value(refresh=True), 0)
