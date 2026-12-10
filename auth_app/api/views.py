"""Public account activation endpoint."""

from django.core.exceptions import ValidationError
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from auth_app.services.activation import activate_account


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
