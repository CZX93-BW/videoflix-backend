# Test plan

[Planning overview](00_START.plan.md)

Use red–green–refactor. Start with small behavior tests, then implement the feature. Run Django `TestCase` and DRF `APITestCase` against a real PostgreSQL test database in the container. Use a Redis test namespace or a separate test database and preserve production and local development data. Use Django's in-memory email backend and mock FFmpeg subprocess and queue calls at their boundaries. Run dedicated integration checks with real conversion and an actual RQ worker.

## Test matrix

| ID | Scope | Expected behavior |
| --- | --- | --- |
| AT-01 | Registration, email validation, case-insensitive duplicates, confirmation, hashing, inactive account | 201 with the documented body and generic validation errors |
| AT-02 | Valid and expired activation, wrong purpose, invalid UID, reuse, and concurrent activation | One successful 200 response. Invalid attempts return 400. |
| AT-03 | Valid login, wrong credentials, unknown and inactive account | Correct cookies or a uniform error |
| AT-04 | Logout with missing, valid, altered, or revoked refresh token | Contract status and cleared cookies. A revoked token cannot renew access. |
| AT-05 | Refresh with missing, expired, altered, revoked, or valid token | 400, 401, or 200 as applicable. Only the access cookie is renewed. |
| AT-06 | Reset for known and unknown addresses, invalid input | Same public acknowledgement for valid addresses. Only eligible accounts receive mail. |
| AT-07 | Valid and expired reset, reuse, invalid password | A valid link is required for password change. The previous password stops working. |
| AT-08 | Missing, expired, or wrong JWT type on all video GET requests | Access requires a valid access token. |
| AT-09 | Empty list, multiple genres, ready filter, sorting, and thumbnail URLs | Exact JSON structure listing only processed videos |
| AT-10 | Playlist and segment for each resolution, missing output, unsupported resolution, invalid filename, and path validation | Correct MIME type and content, or 404 or 401 as applicable |
| AT-11 | Direct Nginx media URLs, private paths, and symlinks | Source and HLS require authorization. |
| AT-12 | Allowed, disallowed, missing, and `null` origins, preflight, cookie flags, and Admin CSRF | Disallow unauthorized changes and preserve compatibility with the course frontend. |
| AT-13 | Valid upload, wrong extension or container, low resolution, and missing video track | Validate before publication. |
| AT-14 | Enqueue after commit, rollback, duplicate job, retry, timeout, permanent failure, and deletion races | Keep a consistent status and withhold incomplete output. |
| AT-15 | Cache hit, miss, TTL, edits, deletion, category changes, processing, and races | Serve fresh data after invalidation. |
| AT-16 | HTML and plain-text mail, recipient, link, and delivery errors | Correct templates and error logs free of credentials |
| AT-17 | Real FFmpeg output, HLS.js, quality switching, seeking, and fullscreen | Playback at 480p, 720p, and 1080p through protected file routes |
| AT-18 | Real SMTP delivery and link workflows | The recipient receives the email and it renders correctly. |
| AT-19 | Clean Docker start, restart, migrations, Admin, and volumes | Start with the original course files and retain persisted data. |

## Measurement and tools

Use Coverage.py with `branch = True`. Require at least 95% line coverage, aim for 100%, and report branch coverage separately. The plan also proposes at least 95% combined coverage. Generated migrations and tests can be excluded from measuring production code if that exclusion is documented. Count business failure paths and report actual coverage. The test configuration must document which parts of an integration are real and which are mocked.

Planned commands after setup

```sh
docker compose exec backend python manage.py check
docker compose exec backend python -m coverage run --branch manage.py test
docker compose exec backend python -m coverage report --fail-under=95
docker compose exec backend python manage.py makemigrations --check --dry-run
docker compose exec backend python -m ruff check .
docker compose exec backend python -m ruff format --check .
```

Document the separate integration suite after setup. Postman checks actual API responses and a browser checks the course frontend workflow. Record test results and runtime environments only after each run. Run Docker verification on Windows and label the additional Linux and macOS instructions according to the tests actually performed.
