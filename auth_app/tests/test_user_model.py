"""Check the initial user model against PostgreSQL and Django Admin."""

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse


class UserModelTests(TestCase):
    """Verify account storage, custom user creation and Admin access."""

    def setUp(self):
        """Resolve Django's configured user model for account tests."""
        self.users = get_user_model().objects
        self.password = "a-local-test-password"

    def test_create_user_generates_unique_usernames_and_hashes_password(self):
        """Generate distinct internal usernames and store password hashes."""
        first = self.users.create_user(
            email="  Bastian@Example.Test  ", password=self.password
        )
        second = self.users.create_user(
            username="explicit", email="second@example.test"
        )

        third = self.users.create_user(email="third@example.test")

        self.assertTrue(first.username)
        self.assertNotEqual(first.username, third.username)
        self.assertEqual(second.username, "explicit")
        self.assertNotEqual(first.username, second.username)
        self.assertEqual(first.email, "bastian@example.test")
        self.assertNotEqual(first.password, self.password)
        self.assertTrue(first.check_password(self.password))
        self.assertFalse(second.has_usable_password())

    async def test_async_creation_uses_the_same_account_rules(self):
        """Apply the same account creation rules in the async manager."""
        first = await self.users.acreate_user(email="FirstAsync@Example.Test")
        second = await self.users.acreate_user(
            username="async-user", email="SecondAsync@Example.Test"
        )
        admin = await self.users.acreate_superuser(
            "async-admin", "AdminAsync@Example.Test"
        )

        self.assertTrue(first.username)
        self.assertEqual(first.email, "firstasync@example.test")
        self.assertEqual(second.username, "async-user")
        self.assertEqual(admin.email, "adminasync@example.test")
        self.assertTrue(admin.is_superuser)

    def test_superuser_signature_matches_the_docker_entrypoint(self):
        """Accept the superuser arguments passed by the Docker entrypoint."""
        user = self.users.create_superuser(
            username="admin",
            email="Admin@Example.Test",
            password=self.password,
        )

        self.assertEqual(user.get_username(), "admin")
        self.assertEqual(user.email, "admin@example.test")
        self.assertTrue(user.is_active)
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.check_password(self.password))

    def test_create_user_requires_an_email(self):
        """Require an email address when using the account manager."""
        for email in (None, "   "):
            with self.subTest(email=email):
                with self.assertRaisesMessage(
                    ValueError, "An email address is required."
                ):
                    self.users.create_user(username="missing-email", email=email)

    def test_postgresql_rejects_case_variant_without_manager_normalization(self):
        """Enforce case-insensitive email uniqueness at database level."""
        model = get_user_model()
        model.objects.create(username="first", email="First@Example.Test")

        with self.assertRaisesMessage(IntegrityError, "auth_user_email_ci_unique"):
            with transaction.atomic():
                model.objects.create(username="second", email="first@example.test")

    def test_createsuperuser_command_saves_the_custom_model(self):
        """Create a staff account with Django's management command."""
        call_command(
            "createsuperuser",
            username="cli-admin",
            email="Cli@Example.Test",
            interactive=False,
            verbosity=0,
        )
        user = self.users.get(username="cli-admin")

        self.assertEqual(user.email, "cli@example.test")
        self.assertTrue(user.is_superuser)

    def test_admin_login_uses_the_username(self):
        """Authenticate valid Admin credentials via the internal username."""
        user = self.users.create_superuser("admin", "admin@example.test", self.password)

        response = self.client.post(
            reverse("admin:login"),
            {
                "username": "admin",
                "password": self.password,
                "next": reverse("admin:index"),
            },
        )

        self.assertRedirects(response, reverse("admin:index"))
        self.assertEqual(self.client.session["_auth_user_id"], str(user.pk))

    def test_admin_can_create_users_with_an_email(self):
        """Save an account with its email from the Admin add form."""
        admin = self.users.create_superuser(
            "admin", "admin@example.test", self.password
        )
        self.client.force_login(admin)

        response = self.client.post(
            reverse("admin:auth_app_user_add"),
            {
                "username": "created-in-admin",
                "email": "Created@Example.Test",
                "usable_password": "true",
                "password1": self.password,
                "password2": self.password,
            },
        )

        self.assertEqual(response.status_code, 302)
        user = self.users.get(username="created-in-admin")
        self.assertEqual(user.email, "created@example.test")
        self.assertTrue(user.check_password(self.password))
