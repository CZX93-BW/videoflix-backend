"""Validate the public registration request."""

from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from auth_app.models import User


class RegistrationSerializer(serializers.Serializer):
    """Validate email and matching passwords before creating an account."""

    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    confirmed_password = serializers.CharField(write_only=True, trim_whitespace=False)

    def to_internal_value(self, data):
        """Require strings instead of coercing JSON numbers into credentials."""
        if isinstance(data, dict):
            for name in self.fields:
                if name in data and not isinstance(data[name], str):
                    raise serializers.ValidationError({name: "Expected a string."})
        return super().to_internal_value(data)

    def validate(self, attrs):
        email = User.objects.normalize_email(attrs["email"])
        if attrs["password"] != attrs.pop("confirmed_password"):
            raise serializers.ValidationError("Passwords do not match.")
        validate_password(attrs["password"], User(email=email))
        attrs["email"] = email
        return attrs
