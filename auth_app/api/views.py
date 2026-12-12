"""Account authentication and password reset endpoints."""

from django.core.exceptions import ValidationError
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from redis.exceptions import RedisError
from rest_framework.exceptions import ParseError
from rest_framework.exceptions import ValidationError as SerializerValidationError
from rest_framework.parsers import JSONParser
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import AuthenticationFailed, TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from auth_app.api.cookies import (
    ACCESS_COOKIE_NAME,
    REFRESH_COOKIE_NAME,
    expire_auth_cookies,
    set_login_cookies,
    set_token_cookie,
)
from auth_app.api.permissions import TrustedOrigin
from auth_app.api.serializers import (
    LoginSerializer,
    PasswordConfirmSerializer,
    PasswordResetSerializer,
    RegistrationSerializer,
)
from auth_app.services.activation import activate_account
from auth_app.services.password_reset import (
    confirm_password_reset,
    request_password_reset,
)
from auth_app.services.refresh import refresh_access_token
from auth_app.services.registration import register_account


@method_decorator(never_cache, name="dispatch")
class ActivationView(APIView):
    """Activate through the documented GET route without creating a session."""

    authentication_classes = []
    permission_classes = [AllowAny]
    http_method_names = ["get", "options"]

    def get(self, request, uidb64, token):
        """Return the same error for all invalid activation links."""
        try:
            activate_account(uidb64, token)
        except ValidationError:
            return Response(
                {"detail": "Invalid or expired activation link."}, status=400
            )
        return Response({"message": "Account successfully activated."})


@method_decorator(never_cache, name="dispatch")
class RegistrationView(APIView):
    """Accept registrations from the configured frontend."""

    authentication_classes = []
    permission_classes = [TrustedOrigin]
    parser_classes = [JSONParser]
    http_method_names = ["post", "options"]

    def post(self, request):
        """Return the public account data and its activation token."""
        try:
            serializer = RegistrationSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            user, token = register_account(**serializer.validated_data)
        except (ParseError, SerializerValidationError, ValidationError):
            return Response({"detail": "Invalid registration data."}, status=400)
        except RedisError:
            return Response(
                {"detail": "Activation email could not be queued."}, status=503
            )
        return Response(
            {"user": {"id": user.pk, "email": user.email}, "token": token},
            status=201,
        )


@method_decorator(never_cache, name="dispatch")
class LoginView(APIView):
    """Set API cookies after successful email login."""

    authentication_classes = []
    permission_classes = [TrustedOrigin]
    parser_classes = [JSONParser]
    http_method_names = ["post", "options"]

    def post(self, request):
        """Return the course login response and store both JWTs as cookies."""
        try:
            serializer = LoginSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
        except (ParseError, SerializerValidationError):
            return Response({"detail": "Invalid email or password."}, status=401)
        user = serializer.validated_data["user"]
        response = Response(
            {
                "detail": "Login successful",
                "user": {"id": user.pk, "username": user.email},
            }
        )
        set_login_cookies(response, user)
        return response


@method_decorator(never_cache, name="dispatch")
class RefreshView(APIView):
    """Refresh access independently of the current access cookie."""

    authentication_classes = []
    permission_classes = [TrustedOrigin]
    http_method_names = ["post", "options"]

    def post(self, request):
        """Keep the original refresh token and issue a new access cookie."""
        raw_token = request.COOKIES.get(REFRESH_COOKIE_NAME)
        if not raw_token:
            return Response({"detail": "Refresh token missing."}, status=400)
        try:
            access = refresh_access_token(raw_token)
        except (AuthenticationFailed, TokenError):
            return Response({"detail": "Invalid or expired refresh token."}, status=401)
        response = Response({"detail": "Token refreshed", "access": str(access)})
        set_token_cookie(response, ACCESS_COOKIE_NAME, access)
        return response


@method_decorator(never_cache, name="dispatch")
class LogoutView(APIView):
    """Revoke the current refresh token and clear the browser's API cookies."""

    authentication_classes = []
    permission_classes = [TrustedOrigin]
    http_method_names = ["post", "options"]

    def post(self, request):
        """Clear both cookies even when the refresh token cannot be revoked."""
        response = self.logout_response(request.COOKIES.get(REFRESH_COOKIE_NAME))
        expire_auth_cookies(response)
        return response

    def logout_response(self, raw_token):
        """Report whether the refresh token was successfully revoked."""
        if not raw_token:
            return Response({"detail": "Refresh token missing."}, status=400)
        try:
            RefreshToken(raw_token).blacklist()
        except TokenError:
            return Response({"detail": "Invalid or expired refresh token."}, status=400)
        return Response(
            {
                "detail": "Logout successful! All tokens will be deleted. "
                "Refresh token is now invalid."
            }
        )


@method_decorator(never_cache, name="dispatch")
class PasswordConfirmView(APIView):
    """Change a password using a one-time reset link."""

    authentication_classes = []
    permission_classes = [TrustedOrigin]
    parser_classes = [JSONParser]
    http_method_names = ["post", "options"]

    def post(self, request, uidb64, token):
        """Return the course response without starting a session."""
        try:
            serializer = PasswordConfirmSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            confirm_password_reset(
                uidb64, token, serializer.validated_data["new_password"]
            )
        except (ParseError, SerializerValidationError, ValidationError):
            return Response({"detail": "Invalid reset link or password."}, status=400)
        return Response({"detail": "Your Password has been successfully reset."})


@method_decorator(never_cache, name="dispatch")
class PasswordResetView(APIView):
    """Accept an email address without disclosing whether it has an account."""

    authentication_classes = []
    permission_classes = [TrustedOrigin]
    parser_classes = [JSONParser]
    http_method_names = ["post", "options"]

    def post(self, request):
        """Return the course response for every valid email address."""
        try:
            serializer = PasswordResetSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
        except (ParseError, SerializerValidationError):
            return Response({"detail": "Invalid email address."}, status=400)
        request_password_reset(serializer.validated_data["email"])
        return Response({"detail": "An email has been sent to reset your password."})
