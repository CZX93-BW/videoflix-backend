"""Build account emails and queue their delivery after database commit."""

from email.mime.image import MIMEImage
from pathlib import Path
from urllib.parse import urlencode

import django_rq
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode


def frontend_account_url(page, user, token):
    """Put the signed link parameters on the existing frontend page."""
    parameters = {"uid": urlsafe_base64_encode(force_bytes(user.pk)), "token": token}
    base_url = settings.FRONTEND_BASE_URL.rstrip("/")
    return f"{base_url}/pages/auth/{page}.html?{urlencode(parameters)}"


def activation_url(user, token):
    """Point to the unchanged frontend with the original activation token."""
    return frontend_account_url("activate", user, token)


def attach_logo(message):
    """Embed the course logo without a remote image request."""
    path = Path(__file__).resolve().parent.parent / "assets" / "videoflix-logo.png"
    logo = MIMEImage(path.read_bytes(), _subtype="png")
    logo.add_header("Content-ID", "<videoflix-logo>")
    logo.add_header("Content-Disposition", "inline", filename="videoflix-logo.png")
    message.mixed_subtype = "related"
    message.attach(logo)


def build_account_message(user, subject, template_name, context):
    """Render text and HTML alternatives with the embedded logo."""
    template = f"auth_app/emails/{template_name}"
    message = EmailMultiAlternatives(
        subject=subject,
        body=render_to_string(f"{template}.txt", context),
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[user.email],
    )
    message.attach_alternative(
        render_to_string(f"{template}.html", context), "text/html"
    )
    attach_logo(message)
    return message


def activation_message(user, token):
    """Render the account activation mail for one recipient."""
    context = {"name": user.first_name or "Videoflix user"}
    context["activation_url"] = activation_url(user, token)
    return build_account_message(user, "Confirm your email", "activation", context)


def password_reset_message(user, token):
    """Render the password reset mail for one recipient."""
    context = {"reset_url": frontend_account_url("confirm_password", user, token)}
    return build_account_message(user, "Reset your password", "password_reset", context)


def enqueue_activation_email(user_id, token):
    """Let django-rq defer enqueueing until the current transaction commits."""
    return django_rq.get_queue("default").enqueue(
        "auth_app.tasks.send_activation_email",
        user_id,
        token,
        description="Send activation email",
    )


def enqueue_password_reset_email(user_id, token):
    """Queue the token issued for the account at request time."""
    return django_rq.get_queue("default").enqueue(
        "auth_app.tasks.send_password_reset_email",
        user_id,
        token,
        description="Send password reset email",
    )
