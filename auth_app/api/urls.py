"""Account API routes."""

from django.urls import path

from auth_app.api.views import (
    ActivationView,
    LoginView,
    LogoutView,
    RefreshView,
    RegistrationView,
)

app_name = "auth"

urlpatterns = [
    path("register/", RegistrationView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("token/refresh/", RefreshView.as_view(), name="token-refresh"),
    path(
        "activate/<str:uidb64>/<str:token>/", ActivationView.as_view(), name="activate"
    ),
]
