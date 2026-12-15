<h1 align="center">Videoflix Backend</h1>
<p align="center">Python 3.12 · Django 5.2 LTS · Django REST Framework · PostgreSQL · Redis · Docker</p>

Videoflix is a backend project from the Developer Akademie course. The course
frontend runs separately and connects to the backend through its API.
Developed as part of the Developer Akademie GmbH advanced training program.
Entwickelt im Rahmen des Weiterbildungsprogramms der Developer Akademie GmbH.

## Table of contents

- [Features and stack](#features-and-stack)
- [Requirements](#requirements)
- [Quickstart](#quickstart)
- [Local configuration](#local-configuration)
- [Start](#start)
- [Frontend and demo](#frontend-and-demo)
- [API endpoints](#api-endpoints)
- [Account email delivery](#account-email-delivery)
- [Development approach](#development-approach)
- [Quality assurance](#quality-assurance)
- [Project documentation](#project-documentation)
- [Troubleshooting](#troubleshooting)
- [Scope](#scope)

## Features and stack

The project contains the Django configuration, a custom account model, Django
Admin and the initial migration. The account manager normalises email addresses,
and PostgreSQL enforces case-insensitive email uniqueness. Django Admin uses the
internal username for login.

Account activation accepts signed links for inactive accounts. Links expire after
24 hours and cannot be reused after activation, including concurrent requests.
Registration creates an inactive account and queues a plain text and HTML
activation message with an embedded logo. The RQ worker skips obsolete links.

The video catalogue stores categories, video metadata and processing status in
PostgreSQL. A new video starts as pending. `GET /api/video/` returns the
ready videos to viewers with a valid access cookie. The response is a JSON
array ordered by creation time, newest first, with the higher ID first on
a tie. Each entry holds the video ID, timestamp, title, description, absolute
thumbnail URL and category name. Redis caches the shared metadata for 15 minutes.
Video and category changes switch the cache generation after commit. If Redis
cannot serve the cache, the API loads the catalogue from PostgreSQL.

Streaming requires a valid access cookie on each request. The player loads
`GET /api/video/<id>/<resolution>/index.m3u8` and follows the segment URLs in
the playlist, such as `GET /api/video/<id>/<resolution>/000.ts/`.
Ready videos support 480p, 720p and 1080p. Playlists use
`application/vnd.apple.mpegurl` and segments use `video/MP2T`.

Original videos use private storage at `protected_media/videos/<id>/original.mp4`.
Generated thumbnails use `media/thumbnails/<id>.jpg`. FFprobe checks that an
upload is an MP4 with a video track and at least 1080 pixels of visible height
after rotation. The local limits are 250 MiB and five minutes.

Sign in to Django Admin at `http://localhost:8000/admin/` with the admin
username. Under **Video app**, create a category, then add a video with a title,
description, category and MP4 source. Django validates the upload before saving
it and shows the video as **Pending**. You can edit the metadata afterward.
The saved source is read-only. RQ picks up the conversion after the upload is
committed. The admin shows **Processing** while FFmpeg runs and **Ready** after
the 480p, 720p and 1080p HLS variants and the JPEG thumbnail have been saved.
To start a **Pending** video uploaded before the worker was connected, open it
and click **Save**. **Failed** indicates an enqueue, encoding or storage error.
To retry it, select the video in the list and run **Retry selected video conversions**.
The action also accepts a **Pending** video whose RQ job has disappeared.

To delete a video, open it and use **Delete**. The worker removes the source,
HLS files and thumbnail after the database commit. Videos in **Processing**
can be deleted after their conversion ends.

The course Docker setup runs PostgreSQL, Redis, a Python 3.12 Alpine backend and
Nginx. Gunicorn and the RQ worker share the backend container. FFmpeg and FFprobe
are installed by the Dockerfile. Python dependencies are pinned in `requirements.txt`.

## Requirements

- Docker Desktop on Windows or macOS, or Docker Engine with the Compose plugin on Linux.
- Docker configured to run Linux containers.
- Host port `8000` available for Nginx.

## Quickstart

Open a terminal in the backend directory and create the local configuration.

### Windows CMD

```cmd
if not exist .env copy .env.example .env
notepad .env
```

### Linux and macOS

```sh
test -f .env || cp .env.example .env
chmod +x backend.entrypoint.sh
${EDITOR:-vi} .env
```

## Local configuration

Choose new, separate values for `SECRET_KEY`, `DB_PASSWORD` and
`DJANGO_SUPERUSER_PASSWORD`. Use a long random secret key and your own passwords.
The first start creates the database user and admin account with these passwords.
Set the admin name and email through `DJANGO_SUPERUSER_USERNAME` and
`DJANGO_SUPERUSER_EMAIL`.

Inside Compose, PostgreSQL is available at `db:5432` and Redis at `redis:6379`.
The cache uses Redis DB 1 and the worker queue uses DB 0. The default email backend
writes to the console during local development.

The supplied `.env.template` is retained with the course files. `.env.example`
contains the settings for this project and is the starting point for local setup.
`AUTH_COOKIE_SECURE` defaults to `False` for local HTTP. Set it to `True` when the
backend is served over HTTPS.

## Start

Start Docker and wait for the engine to be ready. Then run these commands from
the backend directory.

```sh
docker compose config --quiet
docker compose up --build -d
docker compose ps
docker compose logs --tail=80 backend
```

The entrypoint collects static files, applies migrations and creates the admin
account on the first start. Open the [Django Admin](http://127.0.0.1:8000/admin/)
and sign in with the username and password from your `.env`.

Build, startup, admin login and container recreation were verified with Docker
Desktop on Windows. The admin account remained available after `docker compose down`
and `docker compose up -d`. The [test results](docs/development/test_results.md)
record the checks. The host setup instructions for Linux and macOS have not been
tested on those systems.

Before rebuilding, check the project directory for private media and local
artifacts. The course Dockerfile copies the build context into the image.

## Frontend and demo

The course frontend uses `http://127.0.0.1:5500` and calls the API at
`http://127.0.0.1:8000/api/`. Registration, activation and the password reset
flow were checked with the course frontend on Windows. The isolated Linux
browser run also verified playback in all three resolutions, seeking, fullscreen
and logout. Follow the [demo and clean-start guide](docs/DEMO_FLOW.md).

## API endpoints

Django Admin is available at `/admin/`.

| Method | Endpoint | Result |
| --- | --- | --- |
| POST | `/api/register/` | Creates an inactive account and queues an activation email. Returns 201 with the account ID, email and activation token. |
| GET | `/api/activate/<uidb64>/<token>/` | Activates the account once; returns 200 or a generic 400 for an invalid link. |
| POST | `/api/login/` | Signs in an active account by email and password. Returns 200 and two HttpOnly cookies. |
| POST | `/api/logout/` | Revokes the refresh token and expires both cookies. Returns 200 or 400 for a missing or invalid refresh cookie. |
| POST | `/api/token/refresh/` | Uses the refresh cookie to issue a fresh access cookie. Returns 200, 400 for a missing cookie or 401 for an invalid refresh. |
| POST | `/api/password_reset/` | Accepts a reset request and queues an email for eligible accounts. Returns the same 200 response for any valid email address. |
| POST | `/api/password_confirm/<uidb64>/<token>/` | Changes the password using a valid one-time link. Returns 200 or 400 for an invalid link or password. |
| GET | `/api/video/` | Lists ready videos, newest first. Requires an access cookie. |
| GET | `/api/video/<movie_id>/<resolution>/index.m3u8` | Serves an authenticated HLS playlist as `application/vnd.apple.mpegurl`. Returns 404 when unavailable. |
| GET | `/api/video/<movie_id>/<resolution>/<segment>/` | Streams an authenticated MPEG-TS segment as `video/MP2T`. Returns 404 when unavailable. |

Send `email`, `password` and `confirmed_password` as JSON when registering.
The browser's Origin must match an entry in `CORS_ALLOWED_ORIGINS` exactly.
Set the same Origin header in Postman, for example `http://127.0.0.1:5500` for
the default setup. Registration and activation set no login cookies.
Login accepts `email` and `password` as JSON with the same Origin requirement.
It returns the account ID and email in `user.username`. The two host-only cookies
use `Path=/api/` and `SameSite=Lax`. Access expires after 30 minutes and refresh
after seven days. The browser sends the cookies to the API. Keep the frontend
and backend on the same host name locally, such as `127.0.0.1`.

A password change invalidates the account's existing access and refresh tokens.
Sign in again after resetting a password or updating from a revision that issued
tokens before this check was enabled.

Refresh requires the configured Origin and the `refresh_token` cookie. Send an
empty POST body. The response includes the new access token as `access`, and the
browser takes it from the `access_token` cookie. The original refresh cookie
retains its expiry. Protected API views require an access cookie.

Logout accepts an empty POST body with the configured Origin. It expires both
cookies when the refresh cookie is missing or invalid as well. A refresh token
revoked by logout can no longer renew access. An already issued access token
remains valid until it expires.

Send `{"email":"viewer@example.test"}` with the configured Origin to request a
reset. The 200 response acknowledges the request. Eligible accounts receive
an email through RQ with a link to the course frontend. The worker skips links
that have expired or become invalid before delivery.

Password confirmation requires the configured Origin and matching
`new_password` and `confirm_password` JSON fields. Reset links expire one hour
after the request. A successful password change invalidates the link and does
not sign in the account.

See the [API plan](plan/04_API_VERTRAG.plan.md) for request and response examples.

## Account email delivery

The default queue receives the account ID and the original activation token after
commit. A rollback discards the job. The worker checks that the account is still
inactive and the token still matches before rendering the message. Links use
`FRONTEND_BASE_URL/pages/auth/activate.html?uid=...&token=...`.

SMTP 4xx responses and connection failures request up to three immediate retries,
without a scheduler. Permanent SMTP failures and exhausted retries leave a failed
job. SMTP connections have a 20-second timeout.
An SMTP retry can duplicate a message if the server accepted it before the
connection failed.

If Redis rejects the activation job, registration returns 503 and logs the ID of
the inactive account. After Redis recovers, check whether the job is already
queued before arranging another send. Open `docker compose exec backend python
manage.py shell` and use the ID from the log to queue a fresh link for that account.
Replace the example ID `42` with that ID.

```python
from auth_app.models import User
from auth_app.services.emails import enqueue_activation_email
from auth_app.tokens import make_activation_token

account = User.objects.get(pk=42, is_active=False)
job = enqueue_activation_email(account.pk, make_activation_token(account))
```

Password reset uses the same mail backend, queue and retry rules. A queue
failure is logged on the backend, while the reset endpoint keeps the same
public response. Try the request again once the queue is available.

The local default is the console backend, which writes mail contents to the
backend logs. Keep those logs private. Automated tests use the in-memory backend
and do not send external emails. Delivery through an IONOS mailbox was verified
from Docker using `smtp.ionos.de` on port 587 with STARTTLS. Use the complete
mailbox address as both `EMAIL_HOST_USER` and `DEFAULT_FROM_EMAIL`. Set
`EMAIL_USE_TLS=True`, `EMAIL_USE_SSL=False` and
`EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend` in your local `.env`.
Use the mailbox password for `EMAIL_HOST_PASSWORD`. Recreate the backend after
changing the environment.

```sh
docker compose up -d --no-deps --force-recreate backend
```

## Development approach

Implementation follows the [work packages](plan/11_ARBEITSPAKETE.plan.md).
Tests accompany each package. The [project log](process.md) records the current
implementation and the remaining checks.

## Quality assurance

Run these checks while the Docker services are running.

```sh
docker compose exec backend python manage.py check
docker compose exec backend python manage.py makemigrations --check --dry-run
docker compose exec backend python -m coverage run manage.py test --settings=core.settings_test
docker compose exec backend python -m coverage report --fail-under=95
docker compose exec backend python -m ruff check .
docker compose exec backend python -m ruff format --check .
```

Django creates a separate PostgreSQL test database. Tests use Redis DB 3 for the
cache, DB 2 for the queue and Django's in-memory email backend. The test results
record line coverage, branch coverage and the verified environments. Mail worker
tests use isolated queue names in DB 2 and real forked RQ workers inside the Linux
backend container. No separate test worker needs to be started.

## Project documentation

- [Demo and clean-start guide](docs/DEMO_FLOW.md)
- [Implementation review](docs/IMPLEMENTATION_REVIEW.md)
- [Planning overview](plan/00_START.plan.md)
- [Development progress](docs/development/progress.md)
- [Decisions](docs/development/decisions.md)
- [Test results](docs/development/test_results.md)
- [Issues and resolutions](docs/development/issues.md)

The seven Docker, Nginx and template files including `.gitattributes` come from
the Developer Akademie course. The imported revision is `d7d4850`.
[Course source](https://github.com/Developer-Akademie-Backendkurs/material.videoflix-docker-files/tree/d7d4850fad03c9ad09eacb845f4dd2e4acacc9fa).

The activation email design and logo come from the course frontend at revision
`eec23e0`; [asset details](auth_app/assets/README.md) identify their source.
The [Developer Akademie Learning License](licenses/Developer-Akademie.md) covers
the supplied course materials and their derivatives. This repository includes
the course Docker configuration, the email logo and the adapted email design.

## Troubleshooting

- If Compose cannot connect, check that Docker Desktop or Docker Engine is running.
  Wait for the engine to be ready. `docker version` should show both Client and Server.
- If the backend exits, inspect `docker compose logs backend` and check `.env`.
- The entrypoint requires LF line endings and permission to execute. The supplied
  `.gitattributes` preserves LF for shell scripts. On Linux and macOS, run
  `chmod +x backend.entrypoint.sh` if the bind-mounted file lacks that permission.
- To change the password of an existing admin account, run
  `docker compose exec backend python manage.py changepassword <username>`.

## Scope

Videoflix is submitted as a link to this backend repository. The course frontend
runs locally and separately. The [implementation review](docs/IMPLEMENTATION_REVIEW.md)
records the tested features, open checks and limits of the local setup.
