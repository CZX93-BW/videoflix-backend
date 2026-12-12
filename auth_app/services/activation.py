"""Activate an account once, including concurrent requests."""

from django.core.exceptions import ValidationError
from django.db import transaction

from auth_app.services.accounts import get_account_for_update
from auth_app.tokens import check_activation_token


@transaction.atomic
def activate_account(uidb64, token):
    """Validate and consume the link while holding the account row lock."""
    user = get_account_for_update(uidb64)
    if not check_activation_token(user, token):
        raise ValidationError("Invalid activation link.")
    user.is_active = True
    user.save(update_fields=["is_active"])
