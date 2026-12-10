"""Activate an account once, including concurrent requests."""

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.http import urlsafe_base64_decode

from auth_app.models import User
from auth_app.tokens import check_activation_token


def get_activation_account(uidb64):
    """Decode the account ID and lock its row within the caller's transaction."""
    try:
        user_id = urlsafe_base64_decode(uidb64).decode()
        return User.objects.select_for_update().get(pk=user_id)
    except (ValueError, OverflowError, User.DoesNotExist) as error:
        raise ValidationError("Invalid activation link.") from error


@transaction.atomic
def activate_account(uidb64, token):
    """Validate and consume the link while holding the account row lock."""
    user = get_activation_account(uidb64)
    if not check_activation_token(user, token):
        raise ValidationError("Invalid activation link.")
    user.is_active = True
    user.save(update_fields=["is_active"])
