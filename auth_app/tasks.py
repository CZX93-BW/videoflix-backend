"""Deliver valid account messages through the default RQ worker."""

from smtplib import (
    SMTPException,
    SMTPRecipientsRefused,
    SMTPResponseException,
    SMTPServerDisconnected,
)

from rq import Retry

from auth_app.models import User
from auth_app.services.emails import activation_message, password_reset_message
from auth_app.tokens import check_activation_token, check_password_reset_token


def temporary_mail_error(error):
    """Retry SMTP 4xx responses and interrupted connections only."""
    if isinstance(error, SMTPRecipientsRefused):
        return bool(error.recipients) and all(
            400 <= code < 500 for code, _ in error.recipients.values()
        )
    if isinstance(error, SMTPResponseException):
        return 400 <= error.smtp_code < 500
    if isinstance(error, SMTPServerDisconnected):
        return True
    return isinstance(error, OSError) and not isinstance(error, SMTPException)


def deliver_message(message, failure_message):
    """Bound temporary retries and keep SMTP response details out of errors."""
    try:
        sent = message.send()
    except OSError as error:
        if temporary_mail_error(error):
            return Retry(max=3)
        raise RuntimeError(failure_message) from None
    if sent != 1:
        raise RuntimeError(failure_message)
    return sent


def send_activation_email(user_id, token):
    """Skip obsolete jobs and deliver the token originally issued to the user."""
    user = User.objects.filter(pk=user_id, is_active=False).first()
    if user is None or not check_activation_token(user, token):
        return 0
    return deliver_message(
        activation_message(user, token), "Activation email delivery failed."
    )


def send_password_reset_email(user_id, token):
    """Send only if the originally queued reset token is still valid."""
    user = User.objects.filter(pk=user_id).first()
    if user is None or not check_password_reset_token(user, token):
        return 0
    return deliver_message(
        password_reset_message(user, token), "Password reset email delivery failed."
    )
