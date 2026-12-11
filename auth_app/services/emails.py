"""Build activation messages and enqueue delivery after database commit."""

from email.mime.image import MIMEImage
from pathlib import Path
from urllib.parse import urlencode

import django_rq
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode


def activation_url(user, token):
    """Point to the unchanged frontend with the original activation token."""
    parameters = {"uid": urlsafe_base64_encode(force_bytes(user.pk)), "token": token}
    base_url = settings.FRONTEND_BASE_URL.rstrip("/")
    return f"{base_url}/pages/auth/activate.html?{urlencode(parameters)}"


def attach_logo(message):
    """Embed the course logo without a remote image request."""
    path = Path(__file__).resolve().parent.parent / "assets" / "videoflix-logo.png"
    logo = MIMEImage(path.read_bytes(), _subtype="png")
    logo.add_header("Content-ID", "<videoflix-logo>")
    logo.add_header("Content-Disposition", "inline", filename="videoflix-logo.png")
    message.mixed_subtype = "related"
    message.attach(logo)


def activation_message(user, token):
    """Render text and HTML alternatives for one recipient."""
    context = {"name": user.first_name or "Videoflix user"}
    context["activation_url"] = activation_url(user, token)
    template = "auth_app/emails/activation"
    message = EmailMultiAlternatives(
        subject="Confirm your email",
        body=render_to_string(f"{template}.txt", context),
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[user.email],
    )
    message.attach_alternative(
        render_to_string(f"{template}.html", context), "text/html"
    )
    attach_logo(message)
    return message


def enqueue_activation_email(user_id, token):
    """Let django-rq defer enqueueing until the current transaction commits."""
    return django_rq.get_queue("default").enqueue(
        "auth_app.tasks.send_activation_email",
        user_id,
        token,
        description="Send activation email",
    )
