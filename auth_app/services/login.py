"""Verify credentials for the email-based API login."""

from django.db.models.functions import Lower

from auth_app.models import User


def authenticate_email(email, password):
    """Match the case-insensitive email constraint and verify the password."""
    normalized_email = User.objects.normalize_email(email)
    try:
        user = User.objects.alias(login_email=Lower("email")).get(
            login_email=normalized_email
        )
    except User.DoesNotExist:
        # Match the password hashing work for an existing account.
        User().set_password(password)
        return None
    if user.check_password(password) and user.is_active:
        return user
    return None
