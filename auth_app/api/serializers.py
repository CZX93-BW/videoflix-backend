"""Validate registration, login and password confirmation input."""

from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from auth_app.models import User
from auth_app.services.login import authenticate_email


class StringInputSerializer(serializers.Serializer):
    """Require text values for the credentials declared by the endpoint."""

    def to_internal_value(self, data):
        """Require strings instead of coercing JSON numbers into credentials."""
        if isinstance(data, dict):
            for name in self.fields:
                if name in data and not isinstance(data[name], str):
                    raise serializers.ValidationError({name: "Expected a string."})
        return super().to_internal_value(data)


class CredentialsSerializer(StringInputSerializer):
    """Use the same email and password field rules for registration and login."""

    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True, trim_whitespace=False)


class RegistrationSerializer(CredentialsSerializer):
    """Validate matching passwords and Django's registration rules."""

    confirmed_password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        """Check matching passwords and normalize the registration email."""
        email = User.objects.normalize_email(attrs["email"])
        if attrs["password"] != attrs.pop("confirmed_password"):
            raise serializers.ValidationError("Passwords do not match.")
        validate_password(attrs["password"], User(email=email))
        attrs["email"] = email
        return attrs


class LoginSerializer(CredentialsSerializer):
    """Resolve and verify the active account for a login."""

    def validate(self, attrs):
        """Resolve the active account with the submitted credentials."""
        user = authenticate_email(attrs["email"], attrs["password"])
        if user is None:
            raise serializers.ValidationError("Invalid email or password.")
        return {"user": user}


class PasswordConfirmSerializer(StringInputSerializer):
    """Require two matching new password values."""

    new_password = serializers.CharField(write_only=True, trim_whitespace=False)
    confirm_password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        """Require the new password and its confirmation to match."""
        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError("Passwords do not match.")
        return attrs


class PasswordResetSerializer(StringInputSerializer):
    """Validate the email address from the reset request."""

    email = serializers.EmailField(max_length=254)
