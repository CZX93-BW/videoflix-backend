"""Signed activation links with a lifetime independent of password resets."""

from django.core import signing

ACTIVATION_SALT = "auth_app.account_activation"
ACTIVATION_TIMEOUT = 24 * 60 * 60


def make_activation_token(user):
    """Bind a timestamped activation token to an account and its email."""
    return signing.dumps({"id": user.pk, "email": user.email}, salt=ACTIVATION_SALT)


def check_activation_token(user, token):
    """Accept only an unexpired token for this inactive account."""
    try:
        payload = signing.loads(token, salt=ACTIVATION_SALT, max_age=ACTIVATION_TIMEOUT)
    except signing.BadSignature:
        return False
    return not user.is_active and payload == {"id": user.pk, "email": user.email}
