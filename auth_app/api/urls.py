"""Account API routes."""

from django.urls import path

from auth_app.api.views import ActivationView

app_name = "auth"

urlpatterns = [
    path(
        "activate/<str:uidb64>/<str:token>/", ActivationView.as_view(), name="activate"
    ),
]
