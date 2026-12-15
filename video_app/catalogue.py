"""Cache ready video metadata and separate concurrent catalogue generations."""

import logging
from uuid import uuid4

from django.core.cache import cache
from django.db import connection, transaction
from django.db.models.signals import post_delete, post_save
from redis.exceptions import RedisError

from video_app.models import Category, Video

GENERATION_KEY = "video-catalogue:generation"
logger = logging.getLogger(__name__)


def catalogue_cache_key():
    """Use one namespace per committed version of the catalogue."""
    generation = cache.get_or_set(GENERATION_KEY, lambda: uuid4().hex, timeout=None)
    return f"video-catalogue:data:{generation}"


def store_catalogue(key, entries):
    """Cache metadata for the default timeout when Redis is available."""
    try:
        cache.set(key, entries)
    except RedisError:
        logger.warning("Could not cache the video catalogue.", exc_info=True)


def cached_catalogue(load):
    """Use Redis for committed data and the database during a cache outage."""
    if connection.in_atomic_block:
        return load()
    try:
        key = catalogue_cache_key()
        entries = cache.get(key)
    except RedisError:
        logger.warning("Could not read the video catalogue cache.", exc_info=True)
        return load()
    if entries is not None:
        return entries
    entries = load()
    store_catalogue(key, entries)
    return entries


def invalidate_catalogue():
    """Make earlier catalogue entries inaccessible until their normal expiry."""
    try:
        cache.set(GENERATION_KEY, uuid4().hex, timeout=None)
    except RedisError:
        logger.warning("Could not invalidate the video catalogue.", exc_info=True)


def catalogue_changed(sender, using, **kwargs):
    """Keep the current catalogue generation until the database commits."""
    transaction.on_commit(invalidate_catalogue, using=using)


def register_catalogue_signals():
    """Invalidate on video and category saves or deletes."""
    for model in (Video, Category):
        post_save.connect(catalogue_changed, sender=model)
        post_delete.connect(catalogue_changed, sender=model)
