"""Isolate test data while keeping PostgreSQL and Redis as the backends."""

from .settings import *  # noqa: F403
from .settings import CACHES, RQ_QUEUES

_redis_host = RQ_QUEUES["default"]["HOST"]
_redis_port = RQ_QUEUES["default"]["PORT"]

CACHES = {
    "default": {
        **CACHES["default"],
        "LOCATION": f"redis://{_redis_host}:{_redis_port}/3",
        "KEY_PREFIX": "videoflix-tests",
    }
}
RQ_QUEUES = {"default": {**RQ_QUEUES["default"], "DB": 2}}
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
