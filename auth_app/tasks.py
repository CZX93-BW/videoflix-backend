"""Deliver valid activation messages through the default RQ worker."""

from smtplib import (
    SMTPException,
    SMTPRecipientsRefused,
    SMTPResponseException,
    SMTPServerDisconnected,
)

from rq import Retry

from auth_app.models import User
from auth_app.services.emails import activation_message
from auth_app.tokens import check_activation_token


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


def deliver_activation_message(message):
    """Bound temporary retries and keep SMTP response details out of errors."""
    try:
        sent = message.send()
    except OSError as error:
        if temporary_mail_error(error):
            return Retry(max=3)
        raise RuntimeError("Activation email delivery failed.") from None
    if sent != 1:
        raise RuntimeError("Activation email delivery failed.")
    return sent


def send_activation_email(user_id, token):
    """Skip obsolete jobs and deliver the token originally issued to the user."""
    user = User.objects.filter(pk=user_id, is_active=False).first()
    if user is None or not check_activation_token(user, token):
        return 0
    return deliver_activation_message(activation_message(user, token))
