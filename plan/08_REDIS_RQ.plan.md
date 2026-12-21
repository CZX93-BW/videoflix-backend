# Redis and Django RQ

[Planning overview](00_START.plan.md)

## Cache

Django Redis uses database 1, the prefix `videoflix`, and a 900-second TTL for shared metadata for ready videos. The API authenticates the request before reading the cache. It adds the scheme and host to the thumbnail URL after the cache lookup.

Saving or deleting a video or category changes the cache generation after the database commit. This also applies when a worker marks a video `Ready`. A concurrent query can cache the old catalogue only under the previous key. Requests inside an open database transaction read directly from PostgreSQL.

If Redis fails, the API reads from PostgreSQL and logs the failure. If Redis is unavailable when the generation should change, an old entry may be visible once Redis recovers until its TTL expires.

## Queue

Use Redis DB 0, the `default` queue, and a 900-second default timeout. The original entrypoint starts the worker. Limit monitoring in the Django RQ Admin interface to authorized staff.

| Job | Purpose |
| --- | --- |
| Activation email | Deliver after successful registration |
| Password reset email | Deliver after a valid reset request |
| Video conversion | Generate HLS at three resolutions and a thumbnail |
| Cleanup | Remove associated files after deletion |

Enqueue jobs after the database commit. Handle queueing failures separately from failed jobs so an account or video cannot remain pending unnoticed. Each work package defines how Admin retries the job or requests another eligible delivery. Use the supplied queue service.

## Retries and states

Allow up to three retries after the first attempt for temporary failures. Permanent validation failures end the job. The entrypoint runs `rqworker default` without `--with-scheduler`, so the plan uses immediate retries. Verify the selected RQ version and its treatment of temporary and permanent errors with a real worker. Set `Failed` when the last attempt fails. Worker termination or timeouts must leave a visible result and allow recovery. Processing and cleanup should be idempotent, with a safe Admin retry.

The 900-second timeout applies per job. Use a real FFmpeg run to check whether all three resolutions can be converted reliably in one job. Splitting work by resolution remains an option if the measurement calls for it. Large uploads, queue delays for email, and shared worker supervision remain limits of the course setup.

See [Django RQ](https://github.com/rq/django-rq), [RQ retries](https://python-rq.org/docs/exceptions/), and [django-redis](https://github.com/jazzband/django-redis).

## Evidence in P02b

The existing django-rq `on_db_commit` mode defers enqueueing until commit. Tests cover rollback and visible Redis errors. For temporary SMTP failures, the job returns `Retry(max=3)` to use RQ 3.0.1's bounded immediate retries. Permanent delivery errors raise a generic `RuntimeError` and end the job. Tests with Redis and forked RQ workers verify the final failed state and the three-retry limit. Later packages cover video jobs and interruptions.

## Registration and recovery

P02c creates the inactive account inside a transaction and queues the job after commit. If Redis fails, the endpoint returns 503 and logs the account ID. The account is kept. After Redis recovers, an administrator can queue a new activation job. See [activation recovery](../docs/EMAIL_SERVICE.md#activation-recovery).

## Password reset mail

The reset job uses the same queue and retry rules as activation mail. A Redis error during enqueue is logged without the address or token. The API keeps its generic response. Once Redis recovers, the user can request another reset link.

## Video jobs in P06b

Admin reserves a UUID for pending videos with a source. The job is added to the existing `default` queue after PostgreSQL commits. If enqueueing fails, the video appears as `Failed` and the backend logs the error. The worker claims the job with an atomic state transition. Only the current job can publish finished files.

Temporary operating system errors allow up to three immediate retries. For other errors or exhausted retries, the job marks the video `Failed` and removes incomplete output. RQ reports stopped and abandoned jobs through callbacks. The worker class also handles a conversion process that terminates abruptly. The next RQ registry cleanup detects an abandoned job. P06c adds manual retry in Admin.

## Retry and cleanup in P06c

The Admin action **Retry selected video conversions** accepts failed videos with a source and pending videos without an active RQ job. It removes partial results and assigns a new UUID for the new attempt. It skips queued or running jobs.

Deleting a single video in Admin uses the same row lock as processing. After commit, a job in the `default` queue removes the source, HLS variants, and thumbnails. The job can be run again and skips records that still exist. If Redis fails during enqueueing, cleanup runs directly after commit. A video in `Processing` cannot be deleted.
