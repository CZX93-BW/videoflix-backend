"""Look up accounts by email or by an ID from a signed link."""

from django.core.exceptions import ValidationError
from django.db.models.functions import Lower
from django.utils.http import urlsafe_base64_decode

from auth_app.models import User


def get_account_for_update(uidb64):
    """Decode the account ID and lock its row within the caller's transaction."""
    try:
        user_id = urlsafe_base64_decode(uidb64).decode()
        return User.objects.select_for_update().get(pk=user_id)
    except (ValueError, OverflowError, User.DoesNotExist) as error:
        raise ValidationError("Invalid account link.") from error


def find_account_by_email(email):
    """Match the case-insensitive email constraint used by PostgreSQL."""
    normalized_email = User.objects.normalize_email(email)
    return (
        User.objects.alias(lower_email=Lower("email"))
        .filter(lower_email=normalized_email)
        .first()
    )
