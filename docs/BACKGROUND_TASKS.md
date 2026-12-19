# Background tasks and catalogue cache

Redis holds RQ jobs and cached catalogue metadata. PostgreSQL holds the account and video state used to decide whether a job can proceed.

[README](../README.md#project-documentation) · [Architecture](ARCHITECTURE.md) · [Testing](TESTING.md)

## Table of Contents

- [Worker and Redis databases](#worker-and-redis-databases)
- [Account mail jobs](#account-mail-jobs)
- [Video conversion and cleanup](#video-conversion-and-cleanup)
- [Catalogue cache](#catalogue-cache)

## Worker and Redis databases

| Use | Default Redis database |
| --- | --- |
| RQ `default` queue | 0 |
| Application cache | 1 |
| Test queue | 2 |
| Test cache | 3 |

The backend entrypoint starts `python manage.py rqworker default` alongside Gunicorn. The queue's default job timeout is 900 seconds. The worker extends RQ's subprocess-termination hook to record interrupted conversions. Inspect service and worker output with `docker compose logs backend`. See the [entrypoint](../backend.entrypoint.sh), [settings](../core/settings.py) and [worker class](../video_app/worker.py).

## Account mail jobs

Registration saves the inactive account before enqueueing activation mail. Reset requests enqueue the already-issued token for an eligible account. Jobs hold an account ID and the original token, and the worker checks current eligibility before sending. Temporary delivery failures can retry immediately. The [email guide](EMAIL_SERVICE.md#delivery-failures) explains the retry policy and operator recovery.

## Video conversion and cleanup

The admin schedules a conversion after the source and its processing ID commit. A job claims the pending processing ID through a conditional update. A duplicate or outdated job exits before processing. The worker encodes outside the database transaction and acquires the video row lock for publication.

Temporary operating-system errors can retry up to three times. Permanent errors, timeouts and stopped jobs move the active video to `failed` and trigger cleanup of incomplete output. Retrying in Admin creates a new processing ID after checking that the source is available and the old job is inactive. An individual deletion enqueues cleanup after commit. If Redis rejects that cleanup request, the backend attempts it locally. See [conversion jobs](../video_app/tasks.py), [admin recovery](../video_app/maintenance.py) and [video processing](VIDEO_PROCESSING.md).

## Catalogue cache

The cache stores serialized ready-video metadata for 15 minutes. A committed category or video save or deletion rotates the catalogue generation. A catalogue response loaded during the change stays bound to its old generation. The thumbnail host is applied per request after reading the cached metadata.

When Redis is unavailable, the list reads PostgreSQL. If invalidation fails but the earlier cache data remains reachable, that data can stay visible until its TTL expires. See the [cache implementation](../video_app/catalogue.py), [cache tests](../video_app/tests/test_catalogue_cache.py) and [Redis and RQ plan](../plan/08_REDIS_RQ.plan.md).
