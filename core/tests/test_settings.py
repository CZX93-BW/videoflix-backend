"""Check settings that affect the local runtime and test isolation."""

import os
from pathlib import Path
from unittest.mock import patch

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.core.files.storage import storages
from django.core.handlers.wsgi import WSGIHandler
from django.test import SimpleTestCase, override_settings

from core.environment import env_bool, env_list, required_env


class EnvironmentTests(SimpleTestCase):
    def test_false_strings_disable_the_setting(self):
        for value in ("False", "0", " NO ", "off"):
            with (
                self.subTest(value=value),
                patch.dict(os.environ, {"FEATURE_FLAG": value}),
            ):
                self.assertFalse(env_bool("FEATURE_FLAG", True))

    def test_true_strings_enable_the_setting(self):
        for value in ("True", "1", " YES ", "on"):
            with (
                self.subTest(value=value),
                patch.dict(os.environ, {"FEATURE_FLAG": value}),
            ):
                self.assertTrue(env_bool("FEATURE_FLAG", False))

    def test_missing_boolean_uses_the_supplied_default(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertTrue(env_bool("FEATURE_FLAG", True))
            self.assertFalse(env_bool("FEATURE_FLAG", False))

    def test_invalid_boolean_names_the_setting(self):
        with (
            patch.dict(os.environ, {"FEATURE_FLAG": "sometimes"}),
            self.assertRaisesMessage(ImproperlyConfigured, "FEATURE_FLAG"),
        ):
            env_bool("FEATURE_FLAG", False)

    def test_comma_separated_values_ignore_blank_entries(self):
        with patch.dict(os.environ, {"HOST_LIST": " localhost, , 127.0.0.1 "}):
            self.assertEqual(env_list("HOST_LIST", ""), ["localhost", "127.0.0.1"])
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(env_list("HOST_LIST", "localhost"), ["localhost"])

    def test_required_values_handle_missing_blank_and_set_values(self):
        for values in ({}, {"REQUIRED_VALUE": "   "}):
            with (
                self.subTest(values=values),
                patch.dict(os.environ, values, clear=True),
                self.assertRaisesMessage(ImproperlyConfigured, "Set REQUIRED_VALUE"),
            ):
                required_env("REQUIRED_VALUE")
        with patch.dict(os.environ, {"REQUIRED_VALUE": "test-value"}):
            self.assertEqual(required_env("REQUIRED_VALUE"), "test-value")


class InfrastructureSettingsTests(SimpleTestCase):
    def test_wsgi_entrypoint_exports_a_django_handler(self):
        from core.wsgi import application

        self.assertIsInstance(application, WSGIHandler)

    def test_storage_locations_match_the_docker_mounts(self):
        self.assertEqual(settings.MEDIA_ROOT, settings.BASE_DIR / "media")
        self.assertEqual(settings.STATIC_ROOT, settings.BASE_DIR / "staticfiles")
        self.assertEqual(
            settings.STORAGES["staticfiles"]["BACKEND"],
            "whitenoise.storage.CompressedManifestStaticFilesStorage",
        )

    def test_private_storage_does_not_issue_public_urls(self):
        storage = storages["protected"]
        self.assertEqual(Path(storage.location), settings.BASE_DIR / "protected_media")
        with self.assertRaisesMessage(
            ValueError, "Protected files have no public URL."
        ):
            storage.url("sample.mp4")

    def test_test_settings_keep_real_postgresql_and_isolate_redis(self):
        self.assertEqual(
            settings.DATABASES["default"]["ENGINE"], "django.db.backends.postgresql"
        )
        self.assertEqual(settings.CACHES["default"]["KEY_PREFIX"], "videoflix-tests")
        self.assertTrue(settings.CACHES["default"]["LOCATION"].endswith("/3"))
        self.assertEqual(settings.RQ_QUEUES["default"]["DB"], 2)
        self.assertEqual(settings.RQ_QUEUES["default"]["DEFAULT_TIMEOUT"], 900)
        self.assertEqual(
            settings.EMAIL_BACKEND, "django.core.mail.backends.locmem.EmailBackend"
        )

    @override_settings(CORS_ALLOWED_ORIGINS=["http://127.0.0.1:5500"])
    def test_api_cors_allows_the_configured_origin_only(self):
        origin = "http://127.0.0.1:5500"
        self.assertIn(origin, settings.CORS_ALLOWED_ORIGINS)
        allowed = self.client.get("/api/", headers={"Origin": origin})
        rejected = self.client.get(
            "/api/", headers={"Origin": "https://other.example.test"}
        )

        self.assertEqual(allowed.headers["Access-Control-Allow-Origin"], origin)
        self.assertEqual(allowed.headers["Access-Control-Allow-Credentials"], "true")
        self.assertNotIn("Access-Control-Allow-Origin", rejected.headers)
