"""User model used by Django and the container entrypoint."""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.functions import Lower

from auth_app.managers import AccountManager


class User(AbstractUser):
    """Account with an internal username and a unique email address."""

    email = models.EmailField("email address")
    objects = AccountManager()
    REQUIRED_FIELDS = ["email"]

    class Meta:
        """Require unique email addresses regardless of case."""

        constraints = [
            models.UniqueConstraint(Lower("email"), name="auth_user_email_ci_unique"),
        ]
