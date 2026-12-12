"""Verify credentials for the email-based API login."""

from auth_app.models import User
from auth_app.services.accounts import find_account_by_email


def authenticate_email(email, password):
    """Match the case-insensitive email constraint and verify the password."""
    user = find_account_by_email(email)
    if user is None:
        # Match the password hashing work for an existing account.
        User().set_password(password)
        return None
    if user.check_password(password) and user.is_active:
        return user
    return None
