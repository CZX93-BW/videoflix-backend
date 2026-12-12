"""Issue and validate activation and password reset tokens."""

from django.contrib.auth.tokens import PasswordResetTokenGenerator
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


class AccountPasswordResetTokenGenerator(PasswordResetTokenGenerator):
    """Keep API reset links separate from Django's default reset links."""

    key_salt = "auth_app.password_reset"


password_reset_token = AccountPasswordResetTokenGenerator()


def can_reset_password(user):
    """Allow password resets for active accounts with a usable password."""
    return user.is_active and user.has_usable_password()


def check_password_reset_token(user, token):
    """Require an eligible account and a valid token."""
    return can_reset_password(user) and password_reset_token.check_token(user, token)
