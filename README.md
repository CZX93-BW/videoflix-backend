<h1 align="center">Videoflix Backend</h1>
<p align="center">Python 3.12 · Django 5.2 LTS · Django REST Framework · PostgreSQL · Redis · Docker</p>

Videoflix is a backend project from the Developer Akademie course. The course
frontend runs separately and connects to the backend through its API.

## Table of contents

- [Features and stack](#features-and-stack)
- [Requirements](#requirements)
- [Quickstart](#quickstart)
- [Local configuration](#local-configuration)
- [Start](#start)
- [Frontend and demo](#frontend-and-demo)
- [API endpoints](#api-endpoints)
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
`http://127.0.0.1:8000/api/`. The current local smoke test uses Django Admin.
The browser demo follows the implementation of the authentication and video APIs.

## API endpoints

Django Admin is available at `/admin/`.

| Method | Endpoint | Result |
| --- | --- | --- |
| GET | `/api/activate/<uidb64>/<token>/` | Activates the account once; returns 200 or a generic 400 for an invalid link. |

Activation sets no login cookies. Registration and activation email delivery are
the next parts of P02. The full contract is in the [API plan](plan/04_API_VERTRAG.plan.md).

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
docker compose exec backend python -m coverage report
docker compose exec backend python -m ruff check .
docker compose exec backend python -m ruff format --check .
```

Django creates a separate PostgreSQL test database. Tests use Redis DB 3 for the
cache, DB 2 for the queue and Django's in-memory email backend. The test results
record line coverage, branch coverage and the verified environments.

## Project documentation

- [Planning overview](plan/00_START.plan.md)
- [Development progress](docs/development/progress.md)
- [Decisions](docs/development/decisions.md)
- [Test results](docs/development/test_results.md)
- [Issues and resolutions](docs/development/issues.md)

The seven Docker, Nginx and template files including `.gitattributes` come from
the Developer Akademie course. The imported revision is `d7d4850`.
[Course source](https://github.com/Developer-Akademie-Backendkurs/material.videoflix-docker-files/tree/d7d4850fad03c9ad09eacb845f4dd2e4acacc9fa).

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

Videoflix is a local backend submission for the course. Registration, activation
email delivery, cookie-based JWT authentication and HLS playback follow in the
remaining work packages.
