"""Read environment settings in one format across local and Docker runs."""

import os

from django.core.exceptions import ImproperlyConfigured


def required_env(name):
    """Read a required value without falling back to example credentials."""
    value = os.getenv(name)
    if value is None or not value.strip():
        raise ImproperlyConfigured(f"Set {name} in the local environment.")
    return value


def env_bool(name, default):
    """Read a boolean flag and reject typos in the environment."""
    value = os.getenv(name)
    if value is None:
        return default

    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False

    raise ImproperlyConfigured(f"{name} must be a boolean value.")


def env_list(name, default):
    """Read comma-separated settings and skip blank entries."""
    values = os.getenv(name, default).split(",")
    return [value.strip() for value in values if value.strip()]
