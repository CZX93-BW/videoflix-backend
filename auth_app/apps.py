"""Django configuration for the accounts app."""

from django.apps import AppConfig


class AuthAppConfig(AppConfig):
    """Register the accounts application in Django and Admin."""

    name = "auth_app"
    verbose_name = "Accounts"
