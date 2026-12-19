# Testing

The project uses Django and Django REST Framework tests, focused worker tests and separate browser checks with the supplied course frontend.

[README](../README.md#project-documentation) · [Local demo](DEMO_FLOW.md) · [Full test log](development/test_results.md)

## Table of Contents

- [Commands](#commands)
- [Test layers](#test-layers)
- [Recorded results](#recorded-results)
- [Coverage and code checks](#coverage-and-code-checks)
- [Evidence boundaries](#evidence-boundaries)

## Commands

Run from the backend directory with the Compose services running. Django creates a separate PostgreSQL test database. The test settings select Redis DB 2 for jobs, DB 3 for cache and Django's in-memory email backend.

```sh
docker compose exec backend python manage.py check
docker compose exec backend python manage.py makemigrations --check --dry-run
docker compose exec backend python -m coverage run manage.py test --settings=core.settings_test
docker compose exec backend python -m coverage report --fail-under=95
docker compose exec backend python -m ruff check .
docker compose exec backend python -m ruff format --check .
```

To focus on the HTTP playback contract:

```sh
docker compose exec backend python manage.py test video_app.tests.test_video_streaming --settings=core.settings_test
```

## Test layers

| Layer | What it exercises | Entry point |
| --- | --- | --- |
| Account and API tests | Field validation, activation, cookies, origin, refresh, logout and reset | [auth_app/tests](../auth_app/tests/) |
| Video API and model tests | Storage constraints, sorting, cache behavior, playlist routes and protected segments | [video_app/tests](../video_app/tests/) |
| Worker and FFmpeg boundaries | Commit behavior, forked RQ execution, retries, timeout handling and cleanup. Targeted failure tests substitute media subprocess behavior. | [Mail worker tests](../auth_app/tests/test_email_worker.py), [video job tests](../video_app/tests/test_video_jobs.py) |
| Browser and Docker acceptance | Real FFmpeg output, real SMTP or local STARTTLS, frontend playback, fresh build and admin login | [Full test log](development/test_results.md) |

## Recorded results

| Evidence | Environment | Result |
| --- | --- | --- |
| P08b Django suite | Windows Docker Desktop | 172 tests passed. Combined coverage displayed as 99%. Django, migrations and Ruff checks passed. |
| P09a Django suite and component start | Isolated Linux run with Alpine backend, PostgreSQL and Redis | 172 tests passed. Entrypoint, Nginx, restart and existing administrator verified. Compose configuration validated. |
| P08a playback | Course frontend with Headless Chrome under Linux | Admin upload, real RQ and FFmpeg, playback at 480p, 720p and 1080p, quality switching, pause, seek, fullscreen and logout. |
| P04c and P08b email | IONOS on Windows and local STARTTLS on Linux | IONOS delivery recorded. A separate local run verified both received links, reset and login with the new password. |
| P09b fresh Docker start | Windows Docker Desktop, checkout `c57d2ae` | Fresh build, stack startup and Admin login confirmed. |

## Coverage and code checks

P09a recorded 1,145 of 1,157 executable statements (98.96%) and 171 of 178 branches (96.07%). Coverage.py displayed the combined result as 99% and passed the configured 95% threshold. Migration and test modules are excluded from coverage measurement. The code-length review counted implementation lines without docstrings, tests or migrations. See [tool settings](../pyproject.toml) and the [acceptance plan](../plan/12_ABNAHME.plan.md).

## Evidence boundaries

The Windows fresh-build confirmation in P09b covers build, startup and Admin login. The table keeps that result separate from the automated suite and the Linux component and browser runs. Native Compose setup on macOS and Linux is documented as an additional setup path. The local HTTP verification covers the course submission. See the [German test plan](../plan/09_TESTPLAN.plan.md) and [security notes](development/security.md).
