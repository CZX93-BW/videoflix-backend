"""Django Admin support for the custom account model."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import AdminUserCreationForm, UserChangeForm

from auth_app.models import User


class AccountCreationForm(AdminUserCreationForm):
    """Include the required email on the standard admin add form."""

    class Meta(AdminUserCreationForm.Meta):
        """Require a username and email when adding accounts in Admin."""

        model = User
        fields = ("username", "email")


class AccountChangeForm(UserChangeForm):
    """Use Django's user change form with the custom model."""

    class Meta(UserChangeForm.Meta):
        """Bind the standard change form to the custom account model."""

        model = User


@admin.register(User)
class AccountAdmin(UserAdmin):
    """Manage accounts with Django's username login and permission controls."""

    form = AccountChangeForm
    add_form = AccountCreationForm
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "username",
                    "email",
                    "usable_password",
                    "password1",
                    "password2",
                ),
            },
        ),
    )
