<h1 align="center">Videoflix Backend</h1>
<p align="center">A backend project from the Developer Akademie course.</p>

## Table of contents

- [Project status](#project-status)
- [Stack](#stack)
- [Local configuration](#local-configuration)
- [Quality assurance](#quality-assurance)
- [Project documentation](#project-documentation)

## Project status

P01a is committed. P01b adds the Django project, the custom account model,
Django Admin, the initial migration and tests. The account manager normalises
email addresses, and PostgreSQL enforces case-insensitive email uniqueness.
Django Admin uses the internal username for login.

P01c adds the Docker services and the local startup instructions.

The project will provide account registration, email activation, cookie-based
JWT authentication and authenticated HLS video playback for the course frontend.
Setup instructions and verified features will be added as implementation progresses.

## Stack

Python 3.12, Django 5.2 LTS, Django REST Framework, PostgreSQL, Redis, Django RQ,
FFmpeg, Docker, Gunicorn and Nginx.

## Local configuration

The Python dependencies are pinned in `requirements.txt` for Python 3.12.
`.env.example` contains the configuration names and local defaults. Set separate
values for `SECRET_KEY`, `DB_PASSWORD` and `DJANGO_SUPERUSER_PASSWORD` in your
local `.env` when setting up the services in P01c.

PostgreSQL and Redis use the planned Compose service names `db` and `redis`.
The cache uses Redis DB 1 and the worker queue uses DB 0. Tests use DB 3 for
the cache, DB 2 for the queue and Django's in-memory email backend.

## Quality assurance

These commands require the installed Python dependencies, configured environment
values and an available PostgreSQL instance. The Docker startup in P01c provides
those services for local checks.

```sh
python manage.py check
python manage.py makemigrations --check --dry-run
python -m coverage run manage.py test --settings=core.settings_test
python -m coverage report
python -m ruff check .
python -m ruff format --check .
```

The P01b component tests ran with Python 3.12 on Alpine and a separate PostgreSQL
instance. The [test results](docs/development/test_results.md) record the results
and the local checks that are still pending.

## Project documentation

- [Planning overview](plan/00_START.plan.md)
- [Work packages](plan/11_ARBEITSPAKETE.plan.md)
- [Development progress](docs/development/progress.md)
- [Decisions](docs/development/decisions.md)
- [Test results](docs/development/test_results.md)
- [Issues and resolutions](docs/development/issues.md)
- [Project log](process.md)
