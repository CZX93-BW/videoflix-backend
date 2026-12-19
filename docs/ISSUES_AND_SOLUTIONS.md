# Issues and solutions

Use this guide to find the cause of the recurring setup, account and video failures encountered during development.

[README](../README.md#project-documentation) · [Testing](TESTING.md) · [Detailed issue log](development/issues.md)

## Table of Contents

- [Startup and Docker](#startup-and-docker)
- [Account and email checks](#account-and-email-checks)
- [Video and worker checks](#video-and-worker-checks)
- [Known course boundaries](#known-course-boundaries)

## Startup and Docker

| Symptom | Cause or check |
| --- | --- |
| Windows Docker Desktop pipe is unavailable | Start Docker Desktop and wait for its Linux engine. This resolved the initial connection failure. |
| Start fails on configuration | Create `.env` next to `docker-compose.yml` and fill all three required secrets from `.env.example`. Check `docker compose config --quiet` and the backend log. |
| Entrypoint fails to execute | Use LF for the script. On Linux and macOS, ensure the bind-mounted file is executable. See [setup](../README.md#quickstart). |
| Container name or port 8000 is in use | The course configuration uses fixed names. Stop the previous Videoflix Compose project from its own checkout before running a clean one. See [clean start](DEMO_FLOW.md#first-start-from-a-clean-checkout). |
| Admin credentials change in `.env` but login fails | The entrypoint creates the user at first start. Change an existing admin password with `docker compose exec backend python manage.py changepassword <username>`. |

## Account and email checks

| Symptom | Cause or check |
| --- | --- |
| Account POST returns `403` | Compare the exact browser origin with `CORS_ALLOWED_ORIGINS`. `localhost` and `127.0.0.1` are different host names. |
| Viewer login or playback returns `401` | Check whether the account is active and the session has valid cookies. After a password change, sign in again. |
| No activation email after registration returns `503` | The inactive account may exist while the activation enqueue failed. Recover Redis, check the queue and follow [activation recovery](EMAIL_SERVICE.md#activation-recovery). |
| SMTP authentication fails | Check the full mailbox address and password in `.env` and recreate the backend. The IONOS run used port 587 with STARTTLS. |
| Reset acknowledges the request but no message arrives | The response is uniform. Check the email backend, address eligibility, Redis and the worker log. See [email delivery](EMAIL_SERVICE.md). |

## Video and worker checks

An invalid MP4, a shortfall in visible resolution, more than five minutes or more than 250 MiB is rejected before conversion. If the video reaches `Failed`, inspect the backend logs and use the Admin retry action once the problem is resolved. A `Ready` video with a missing variant or segment returns `404` for that file. Check the matching video ID, resolution and segment route. See [video processing](VIDEO_PROCESSING.md) and [HLS playback](API_REFERENCE.md#hls-playback).

Rebuild from a clean checkout to keep private media and local files outside the Docker build context. PostgreSQL and public thumbnails use named volumes, while private media stays in the source checkout's bind mount. See [persistence](ARCHITECTURE.md#persistence-and-runtime).

## Known course boundaries

The supplied registration button stays enabled with empty fields, while the form blocks submission. The local API follows the course response with a demonstration activation token and runs over HTTP. The [implementation review](IMPLEMENTATION_REVIEW.md#refinements-and-scope) and [security notes](development/security.md) record those limits alongside the verified backend behavior.
