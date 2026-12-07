"""Creation helpers for email accounts and username-based admin accounts."""

from uuid import uuid4

from django.contrib.auth.models import UserManager


def require_email(email):
    """Require an address when an account is created through the manager."""
    if not email or not email.strip():
        raise ValueError("An email address is required.")


class AccountManager(UserManager):
    """Preserve Django's password handling and superuser creation contract."""

    @classmethod
    def normalize_email(cls, email):
        """Use lowercase for the full login address."""
        return (email or "").strip().lower()

    def create_user(self, username=None, email=None, password=None, **extra_fields):
        """Create a user with a generated username when one is omitted."""
        require_email(email)
        username = username or uuid4().hex
        return super().create_user(username, email, password, **extra_fields)

    async def acreate_user(
        self, username=None, email=None, password=None, **extra_fields
    ):
        """Create a regular user asynchronously."""
        require_email(email)
        username = username or uuid4().hex
        return await super().acreate_user(username, email, password, **extra_fields)

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        """Create a superuser with an explicit username and email."""
        require_email(email)
        return super().create_superuser(username, email, password, **extra_fields)

    async def acreate_superuser(
        self, username, email=None, password=None, **extra_fields
    ):
        """Create a superuser asynchronously."""
        require_email(email)
        return await super().acreate_superuser(
            username, email, password, **extra_fields
        )
