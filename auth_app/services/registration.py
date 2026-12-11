"""Create inactive accounts and arrange activation delivery."""

import logging

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from redis.exceptions import RedisError

from auth_app.models import User
from auth_app.services.emails import enqueue_activation_email
from auth_app.tokens import make_activation_token

logger = logging.getLogger(__name__)


def create_inactive_account(email, password):
    """Use the database constraint to reject duplicate addresses atomically."""
    try:
        return User.objects.create_user(email=email, password=password, is_active=False)
    except IntegrityError as error:
        diagnostic = getattr(error.__cause__, "diag", None)
        if getattr(diagnostic, "constraint_name", None) != "auth_user_email_ci_unique":
            raise
        raise ValidationError("Invalid registration data.") from None


def register_account(email, password):
    """Commit account creation before the mail job can enter the queue."""
    with transaction.atomic(durable=True):
        user = create_inactive_account(email, password)
        token = make_activation_token(user)
    try:
        enqueue_activation_email(user.pk, token)
    except RedisError:
        logger.error("Could not queue activation email for account %s", user.pk)
        raise
    return user, token
