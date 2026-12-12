"""Consume reset links while holding the account row lock."""

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction

from auth_app.services.accounts import get_account_for_update
from auth_app.tokens import check_password_reset_token


@transaction.atomic
def confirm_password_reset(uidb64, token, new_password):
    """Replace the password hash once, including concurrent confirmations."""
    user = get_account_for_update(uidb64)
    if not check_password_reset_token(user, token):
        raise ValidationError("Invalid or expired reset link.")
    validate_password(new_password, user=user)
    user.set_password(new_password)
    user.save(update_fields=["password"])
