# Work packages

[Planning overview](00_START.plan.md)

## Sequence and effort

The schedule is an estimate based on seven hours per day, limited availability on 7 December, and a buffer through Christmas Eve. Tests and documentation are part of each package.

| Package | Scope | Depends on | Target dates | Estimate |
| --- | --- | --- | --- | --- |
| P00 | Review the specifications and settle open questions before implementation | – | 7–8 Dec | 5 h |
| P01 | Docker setup, settings, custom user model and first migration, PostgreSQL and Redis, test and Ruff configuration | P00 | 8–9 Dec | 8 h |
| P02 | Registration, activation, and activation email with RQ | P01 | 9–10 Dec | 9 h |
| P03 | Cookie login, refresh, logout, and origin protection | P02 | 10–11 Dec | 9 h |
| P04 | Password reset, reset email, shared mail code, and IONOS test | P02–03 | 12–13 Dec | 10 h |
| P05 | Category and video models, Admin, upload validation, and file storage | P01 | 14 Dec | 7 h |
| P06 | Job lifecycle, FFmpeg, HLS, thumbnails, failures, and cleanup | P05 | 15–16 Dec | 13 h |
| P07 | Video list, cache, playlists and segments, and protected file access | P03, P06 | 17–18 Dec | 10 h |
| P08 | Real worker, browser, and SMTP integration, plus security review | P04, P07 | 19–20 Dec | 10 h |
| P09 | Documentation, clean-start test, Definition of Done review, and acceptance | P08 | 20–21 Dec | 9 h |

Estimated total: 90 hours. Time windows may overlap during a day. Dependencies determine the implementation order. The schedule leaves time through 24 December for runtime issues, fixes, and rechecks. The official deadline is 5 January 2027. If the project finishes early, keep the agreed feature scope.

## P01 subpackages

| Package | Scope | Depends on |
| --- | --- | --- |
| P01a | Approved plan, development notes, and initial README | Project directory, Git, and GitHub setup |
| P01b | Django project, settings, custom user model, Admin, initial migration, Python dependencies, tests, and Ruff configuration | P01a |
| P01c | Course Docker files, PostgreSQL, Redis, startup verification, and documented integration results | P01b |

The three subpackages cover the original P01 scope. Check each subpackage locally and record the result. The first regular Docker startup follows the introduction of the custom user model and its initial migration.

## P02 subpackages

| Package | Scope | Depends on |
| --- | --- | --- |
| P02a | Activation token, GET activation, expiry, and one-time use, including concurrent requests | P01 |
| P02b | HTML and plain-text activation email, frontend link, and RQ delivery | P02a |
| P02c | Registration, validation, inactive account, origin check, and mail job after commit | P02a–b |

Build the activation endpoint first, then add mail delivery and connect the two through registration. The origin check starts with the public POST in P02c. P03 reuses it for the other authentication endpoints.

## P03 subpackages

| Package | Scope | Depends on |
| --- | --- | --- |
| P03a | Email login, token pair in HttpOnly cookies, and origin protection | P02 |
| P03b | Refresh via cookie and access-cookie authentication for protected endpoints | P03a |
| P03c | Logout, refresh blacklisting, and cookie expiry | P03b |

## P04 subpackages

| Package | Scope | Depends on |
| --- | --- | --- |
| P04a | One-time password change with a reset link and origin check | P03 |
| P04b | Reset-link request, reset email, and delivery via RQ | P04a, P02b |
| P04c | Local email integration with the course frontend and IONOS test | P04b |

## P05 subpackages

| Package | Scope | Depends on |
| --- | --- | --- |
| P05a | Categories, video metadata, status, and initial migration | P01 |
| P05b | File fields, storage paths, and upload validation with FFprobe | P05a |
| P05c | Categories and video upload in Django Admin | P05b |

## P06 subpackages

| Package | Scope | Depends on |
| --- | --- | --- |
| P06a | FFmpeg conversion, HLS checks, and thumbnail in a private working directory | P05c |
| P06b | RQ integration, state transitions, and publication of finished files | P06a |
| P06c | Admin retries and cleanup after deletion | P06b |

## P07 subpackages

| Package | Scope | Depends on |
| --- | --- | --- |
| P07a | Authenticated video list for the course frontend | P03, P06 |
| P07b | Redis cache for video metadata and invalidation | P07a |
| P07c | Protected HLS playlists and segments | P07a, P06 |

## P08 subpackages

| Package | Scope | Status |
| --- | --- | --- |
| P08a | Admin upload, real RQ processing, and playback in the course frontend | Verified on Linux |
| P08b | SMTP and email-link verification and security review | STARTTLS and browser verified on Linux. Tests, migration check, and Ruff also passed on Windows. |

## P09 subpackages

| Package | Scope | Status |
| --- | --- | --- |
| P09a | Fresh source checkout, course checklist review, and submission documentation | Linux component run and Compose configuration verified |
| P09b | Docker rebuild from a fresh checkout and final test evidence | Confirmed with Docker Desktop on Windows at `c57d2ae` |

## Progress record started on 14 December 2026

- P01a and P01b were applied locally, committed, and pushed to GitHub. P01c was applied locally and verified with Docker Desktop on Windows. Build, startup, Admin login, and container recreation succeeded, and the admin account persisted. All 19 tests, the system check, the migration check, and Ruff passed. P01 was complete and locally verified. P01c was pushed in three commits through `515d8ac`.
- P02a was applied locally. All 31 tests against PostgreSQL, the system check, the migration check, and Ruff passed in the Windows Docker setup. It was pushed through `7e9f573`. P02b was applied and verified with Docker Desktop on Windows. All 48 tests and the same checks passed. It was pushed through `15dcb9a`. P02c connected registration and activation email. All 58 tests and the same checks passed in the Windows Docker setup. It was pushed through `bb4cc14`.
- P03a added login. All 65 tests, the system check, the migration check, and Ruff passed in the Windows Docker setup. It was pushed through `178cb29`. P03b added token refresh and access-cookie validation. All 73 tests and the same checks passed. It was pushed through `97ea01b`. P03c added logout and refresh blacklisting. All 79 tests and the same checks passed. It was pushed through `9fa2024`.
- P04a added password confirmation. All 88 tests, the system check, the migration check, and Ruff passed in the Windows Docker setup. It was pushed through `287e1ab`. P04b added the reset request and email job. All 96 tests and the same checks passed. It was pushed through `edea941`. P04c verified activation, login, reset, and IONOS delivery locally. It was pushed through `b78e5cf`.
- P05a added categories and video metadata. The migration, 101 tests, migration check, and Ruff passed in the Windows Docker setup. It was pushed through `692941c`. P05b added file fields and FFprobe validation. The migration, 113 tests, migration check, and Ruff passed. It was pushed through `5bf5a39`. P05c connected validation to Admin upload and kept new videos pending. The browser test, 121 tests, migration check, and Ruff passed. It was pushed through `3a4cc8b`.
- P06a added HLS variants and the thumbnail. Local conversion, 130 tests, the migration check, and Ruff passed in the Windows Docker setup. It was pushed through `a17d8ed`. P06b queued uploads after commit and published files before marking them ready. The existing test video reached `Ready` locally. The migration, 141 tests, migration check, and Ruff passed. It was pushed through `6497e06`. P06c added Admin retries and file cleanup through RQ. Both workflows, 149 tests, the migration check, and Ruff passed. It was pushed through `3bce417`.
- P07a served ready videos through `GET /api/video/`. The browser test, 156 tests, the migration check, and Ruff passed in the Windows Docker setup. It was pushed through `5b4894c`. P07b added the Redis cache and invalidation after commit. The Windows Docker run passed 165 tests with 99% coverage. P07c added HLS playlists and segments through the protected video API. P08a confirmed playback in all three resolutions in the supplied frontend.

## Startup order

P01 includes the custom user model, compatible manager, and `AUTH_USER_MODEL` before the first migration and regular container startup. The entrypoint runs migrations and creates the superuser. P02 builds on this model and includes the activation email, queue integration, and tests. P04 adds password reset.

## Package completion

Verify the package acceptance criteria, run tests and linting, and explain relevant changes to the plan. Record progress, findings, and the specific solutions applied. Mark a feature complete after verification. Each later step builds on the approved behavior of the previous package.
