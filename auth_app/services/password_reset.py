"""Request and consume one-time password reset links."""

import logging

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from redis.exceptions import RedisError

from auth_app.services.accounts import find_account_by_email, get_account_for_update
from auth_app.services.emails import enqueue_password_reset_email
from auth_app.tokens import (
    can_reset_password,
    check_password_reset_token,
    password_reset_token,
)

logger = logging.getLogger(__name__)


@transaction.atomic
def confirm_password_reset(uidb64, token, new_password):
    """Replace the password hash once, including concurrent confirmations."""
    user = get_account_for_update(uidb64)
    if not check_password_reset_token(user, token):
        raise ValidationError("Invalid or expired reset link.")
    validate_password(new_password, user=user)
    user.set_password(new_password)
    user.save(update_fields=["password"])


def request_password_reset(email):
    """Queue a reset for eligible accounts with a uniform public response."""
    user = find_account_by_email(email)
    if user is None or not can_reset_password(user):
        return
    token = password_reset_token.make_token(user)
    try:
        enqueue_password_reset_email(user.pk, token)
    except RedisError:
        logger.error("Password reset email could not be queued.")
