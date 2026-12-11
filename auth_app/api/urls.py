"""Account API routes."""

from django.urls import path

from auth_app.api.views import ActivationView, RegistrationView

app_name = "auth"

urlpatterns = [
    path("register/", RegistrationView.as_view(), name="register"),
    path(
        "activate/<str:uidb64>/<str:token>/", ActivationView.as_view(), name="activate"
    ),
]
