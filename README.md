<h1 align="center">Videoflix</h1>

<h3 align="center">Django REST API for Video Streaming</h3>

<p align="center">
  Upload an MP4 in Django Admin, convert it in the background and stream it
  through the course frontend at 480p, 720p or 1080p.
</p>

<br>

<p align="center">
  <img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&amp;logo=python&amp;logoColor=white">
  <img alt="Django 5.2" src="https://img.shields.io/badge/Django-5.2-092E20?style=for-the-badge&amp;logo=django&amp;logoColor=white">
  <img alt="Django REST Framework" src="https://img.shields.io/badge/Django_REST_Framework-A30000?style=for-the-badge">
  <img alt="PostgreSQL" src="https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&amp;logo=postgresql&amp;logoColor=white">
  <img alt="Redis" src="https://img.shields.io/badge/Redis-A41E11?style=for-the-badge&amp;logo=redis&amp;logoColor=white">
  <img alt="Docker" src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&amp;logo=docker&amp;logoColor=white">
</p>

<p align="center">
  <a href="docs/TESTING.md#recorded-results"><img alt="Recorded Django suite: 172 tests passed" src="https://img.shields.io/badge/Django_tests-172_passed-22863A?style=flat-square"></a>
  <a href="docs/TESTING.md#coverage-and-code-checks"><img alt="Recorded combined coverage: 99 percent" src="https://img.shields.io/badge/Coverage-99%25-22863A?style=flat-square"></a>
  <a href="docs/AUTH_AND_PERMISSIONS.md"><img alt="Authentication: HttpOnly JWT cookies" src="https://img.shields.io/badge/Authentication-JWT_cookies-334155?style=flat-square"></a>
</p>

<br>

<p align="center">
  <strong><a href="#quickstart">Quickstart</a></strong> ·
  <a href="#windows-cmd">Windows</a> ·
  <a href="#linux">Linux</a> ·
  <a href="#macos">macOS</a> ·
  <a href="#frontend-and-demo">Frontend</a> ·
  <a href="#api-endpoints">API</a> ·
  <a href="#project-documentation">Documentation</a>
</p>

---

## Table of Contents

- [Features and stack](#features-and-stack)
- [Requirements](#requirements)
- [Quickstart](#quickstart)
  - [Windows CMD](#windows-cmd)
  - [Linux](#linux)
  - [macOS](#macos)
  - [Local configuration](#local-configuration)
  - [Start the API](#start-the-api)
- [Frontend and demo](#frontend-and-demo)
- [API endpoints](#api-endpoints)
- [Development approach](#development-approach)
- [Quality assurance](#quality-assurance)
- [Project documentation](#project-documentation)
- [Troubleshooting](#troubleshooting)
- [Scope and attribution](#scope-and-attribution)

## Features and stack

| Area | Features |
| --- | --- |
| Accounts | Email registration and activation, login with HttpOnly JWT cookies, refresh, logout and password reset |
| Video management | Category management, validated MP4 upload, conversion status, retry and individual deletion in Django Admin |
| Catalogue | Ready videos ordered newest first, category names, JPEG thumbnails and Redis caching |
| HLS playback | Authenticated playlists and MPEG-TS segments in 480p, 720p and 1080p |
| Background jobs | RQ delivery of activation and reset mail, FFmpeg conversion and media cleanup |

The course Docker setup runs Python 3.12, Django 5.2, Django REST Framework, PostgreSQL, Redis and Nginx. Gunicorn and the RQ worker share the backend container. FFmpeg and FFprobe are installed by the backend image. Dependency versions are pinned in [requirements.txt](requirements.txt).

## Requirements

- Git and a Docker engine with the Compose plugin. On Windows and macOS, use Docker Desktop with Linux containers. On Linux, use Docker Engine with Compose.
- Port `8000` for the backend. The separate course frontend uses port `5500` and can be served with Python 3 on the host.
- A short MP4 with at least 1080 pixels of visible height for the demo. Uploads are limited to 250 MiB and five minutes.

## Quickstart

Clone the backend once, then follow the instructions for your system.

```sh
git clone https://github.com/CZX93-BW/videoflix-backend.git
cd videoflix-backend
```

A fresh Docker build, startup and Admin login were confirmed on Windows with `c57d2ae`. The Linux component verification and the scope of the Linux and macOS setup instructions are recorded in [Testing](docs/TESTING.md#evidence-boundaries).

### Windows CMD

With Docker Desktop running, open CMD in the backend directory.

```cmd
docker compose version
if not exist .env copy .env.example .env
notepad .env
```

### Linux

With Docker Engine running, open a shell in the backend directory.

```sh
docker compose version
test -f .env || cp .env.example .env
chmod +x backend.entrypoint.sh
${EDITOR:-vi} .env
```

### macOS

With Docker Desktop running, open Terminal in the backend directory.

```sh
docker compose version
test -f .env || cp .env.example .env
chmod +x backend.entrypoint.sh
${EDITOR:-vi} .env
```

### Local configuration

Fill the three blank values in [.env.example](.env.example) in your local `.env`. Use separate values for the Django secret, database password and admin password.

| Setting | Local purpose |
| --- | --- |
| `SECRET_KEY` | A long random secret for this installation |
| `DB_PASSWORD` | Password for the PostgreSQL user created on the first start |
| `DJANGO_SUPERUSER_PASSWORD` | Password for the local administrator created on the first start |
| `DJANGO_SUPERUSER_USERNAME` and `DJANGO_SUPERUSER_EMAIL` | Admin username and contact email. The default username is `admin`. |
| `FRONTEND_BASE_URL` | Base for account links. The course frontend uses `http://127.0.0.1:5500`. |
| `CORS_ALLOWED_ORIGINS` | Allowed API frontend origins, including the scheme and port |
| `AUTH_COOKIE_SECURE` | `False` in the local HTTP configuration |
| `EMAIL_BACKEND` | Console backend for the local demo. The SMTP setup is documented in [Account email delivery](docs/EMAIL_SERVICE.md#local-and-smtp-configuration). |

The example uses `db:5432` and `redis:6379` within Compose. Keep `.env` local. The supplied `.env.template` is part of the course setup. After changing email settings, recreate the backend so its worker receives the updated environment. See the [mail configuration](docs/EMAIL_SERVICE.md#local-and-smtp-configuration).

### Start the API

```sh
docker compose config --quiet
docker compose up --build -d
docker compose ps
docker compose logs --tail=80 backend
```

On the first start, the entrypoint collects static files, applies migrations and creates the admin account. Open [Django Admin](http://127.0.0.1:8000/admin/) and sign in with the username and password from your `.env`. For another start from the same checkout, run `docker compose up -d`. `docker compose down` stops the stack and keeps its named volumes.

## Frontend and demo

Clone the course frontend into a separate directory next to `videoflix-backend`. Run this from their parent directory.

```sh
git clone https://github.com/Developer-Akademie-Backendkurs/project.Videoflix.git videoflix-frontend
```

On Windows CMD:

```cmd
py -3 -m http.server 5500 --bind 127.0.0.1 --directory videoflix-frontend
```

On Linux or macOS:

```sh
python3 -m http.server 5500 --bind 127.0.0.1 --directory videoflix-frontend
```

1. Open the [registration page](http://127.0.0.1:5500/pages/auth/register.html), create an account and open the activation link from the backend logs.
2. In [Django Admin](http://127.0.0.1:8000/admin/), create a category and add a video with a title, description and MP4 source. Wait for `Ready`.
3. Sign in with the viewer's email in the course frontend. Open the video and switch between 480p, 720p and 1080p.

The [demo walkthrough](docs/DEMO_FLOW.md) covers playback controls, logout, reset and the fresh-checkout procedure.

## API endpoints

The API is served at `http://127.0.0.1:8000`. Use JSON for request bodies. Account POST requests require a configured `Origin`, and protected video requests use the access cookie returned by login.

| Method | Path | Purpose | Success |
| --- | --- | --- | --- |
| POST | `/api/register/` | Create an inactive account and queue activation mail | 201 |
| GET | `/api/activate/{uidb64}/{token}/` | Activate the account | 200 |
| POST | `/api/login/` | Authenticate and set both cookies | 200 |
| POST | `/api/token/refresh/` | Renew the access cookie | 200 |
| POST | `/api/logout/` | Revoke the presented refresh token and clear both cookies | 200 |
| POST | `/api/password_reset/` | Request a reset link | 200 |
| POST | `/api/password_confirm/{uidb64}/{token}/` | Set a new password with the reset link | 200 |
| GET | `/api/video/` | List ready videos with thumbnails and categories | 200 |
| GET | `/api/video/{movie_id}/{resolution}/index.m3u8` | Fetch the HLS playlist for one resolution | 200 |
| GET | `/api/video/{movie_id}/{resolution}/{segment}/` | Stream a numbered MPEG-TS segment | 200 |

See the [API reference](docs/API_REFERENCE.md) for bodies, response fields and errors, and [Authentication and permissions](docs/AUTH_AND_PERMISSIONS.md) for cookie behavior.

## Development approach

The project tracks the course requirements, endpoint contract and acceptance criteria in German planning documents. Work packages pair implementation with tests and record manual checks separately. The [implementation review](docs/IMPLEMENTATION_REVIEW.md) maps the requirements to the delivered backend and evidence. The [process record](process.md) keeps the development chronology.

## Quality assurance

Run with Compose active in the backend directory.

```sh
docker compose exec backend python manage.py check
docker compose exec backend python manage.py makemigrations --check --dry-run
docker compose exec backend python -m coverage run manage.py test --settings=core.settings_test
docker compose exec backend python -m coverage report --fail-under=95
docker compose exec backend python -m ruff check .
docker compose exec backend python -m ruff format --check .
```

The recorded suite passed **172 tests** at **99% combined coverage**. The test settings use a separate PostgreSQL database, Redis databases for test cache and jobs, and in-memory email delivery. The [test report](docs/TESTING.md) separates automated, browser and Docker acceptance results.

## Project documentation

| Document | What it covers |
| --- | --- |
| [Architecture](docs/ARCHITECTURE.md) | Components, request flow and runtime responsibilities |
| [Data model](docs/DATA_MODEL.md) | Account, category and video relationships and storage |
| [Authentication and permissions](docs/AUTH_AND_PERMISSIONS.md) | Activation, cookies, origin checks, refresh and revocation |
| [API reference](docs/API_REFERENCE.md) | All ten routes, request examples, fields and errors |
| [Account email delivery](docs/EMAIL_SERVICE.md) | Activation and reset messages, console and SMTP setup, retries |
| [Video processing and HLS](docs/VIDEO_PROCESSING.md) | MP4 validation, FFmpeg, publication, playback and recovery |
| [Background tasks and catalogue cache](docs/BACKGROUND_TASKS.md) | RQ jobs, Redis databases, cache expiry and invalidation |
| [Design decisions](docs/DESIGN_DECISIONS.md) | Reasons behind the implemented choices |
| [Testing](docs/TESTING.md) | Test commands, layers and recorded results |
| [Local demo](docs/DEMO_FLOW.md) | Account and playback walkthrough and fresh Docker checkout |
| [Implementation review](docs/IMPLEMENTATION_REVIEW.md) | Course checklist, work packages, evidence and scope |
| [Issues and solutions](docs/ISSUES_AND_SOLUTIONS.md) | Observed failures and steps to resolve them |
| [Planning overview](plan/00_START.plan.md) and [process record](process.md) | German plans, package history and acceptance criteria |

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Docker connection fails | Start Docker Desktop or Docker Engine and wait for the Linux engine. |
| Backend exits during startup | Run `docker compose logs backend` and check `.env` and the three required values. |
| Entrypoint fails to execute | Use LF for shell files and verify `chmod +x backend.entrypoint.sh` on Linux or macOS. |
| Account POST returns `403` | Check the exact frontend origin, including host and port. |
| Video stays `Pending` or becomes `Failed` | Check the worker logs and use the retry action for an eligible video in Admin. |
| Email link is missing | For console email, read the backend logs. For SMTP, verify the mailbox and recreate the backend after changes. |

Use a clean checkout for rebuilds so local media stays outside the course Docker build context. See [Issues and solutions](docs/ISSUES_AND_SOLUTIONS.md) for more checks.

## Scope and attribution

Videoflix is a backend repository for the local Developer Akademie course submission. The supplied frontend runs separately. The [security notes](docs/development/security.md) describe the local HTTP scope and the course contract boundaries.

**Entwickelt im Rahmen des Weiterbildungsprogramms der Developer Akademie GmbH.**

The repository includes the course Docker setup from `d7d4850`, and the account email assets and adapted design from the course frontend at `eec23e0`. The Developer Akademie Learning License covers the supplied course materials and their derivatives. See the [Docker source](https://github.com/Developer-Akademie-Backendkurs/material.videoflix-docker-files/tree/d7d4850fad03c9ad09eacb845f4dd2e4acacc9fa), [email attribution](auth_app/assets/README.md) and [license](licenses/Developer-Akademie.md).
