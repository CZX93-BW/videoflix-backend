# Implementation review

This review maps the Developer Akademie course requirements to the implemented backend and recorded acceptance checks.

[README](../README.md#project-documentation) · [Testing](TESTING.md) · [Local demo](DEMO_FLOW.md)

## Table of Contents

- [Baseline](#baseline)
- [Work package mapping](#work-package-mapping)
- [Acceptance coverage](#acceptance-coverage)
- [Refinements and scope](#refinements-and-scope)

## Baseline

The course checklist, endpoint documentation, supplied frontend and Docker setup define the submission. The backend repository includes the implementation and the course setup with its attribution. The [requirements plan](../plan/01_ANFORDERUNGEN.plan.md), [API contract](../plan/04_API_VERTRAG.plan.md) and [acceptance checklist](../plan/12_ABNAHME.plan.md) retain the working references.

## Work package mapping

| Packages | Implementation | Evidence |
| --- | --- | --- |
| P01 | Django, PostgreSQL, Redis and the course Docker runtime | Fresh startup and Admin login |
| P02 to P04 | Registration, activation, JWT cookies, reset and queued mail | Account API tests, IONOS and local STARTTLS link runs |
| P05 to P06 | Video models, Admin upload and FFmpeg conversion with RQ retry and cleanup | Admin and conversion tests, real worker and synthetic MP4 |
| P07 | Ready-video list, Redis caching, authenticated HLS routes | Catalogue, storage and streaming tests plus browser playback |
| P08 | Integrated browser, SMTP and security review. Password changes revoke existing API tokens. | P08a playback, P08b mail and authentication tests |
| P09 | Fresh-source checks, Windows Docker Desktop acceptance and submission documentation | P09a Linux component run, P09b Windows rebuild and Admin login |

See the [work package plan](../plan/11_ARBEITSPAKETE.plan.md) and [process record](../process.md).

## Acceptance coverage

| Course story or requirement | What was verified |
| --- | --- |
| US-01 Registration and activation | Inactive account, hashed password, email link, one-time activation and generic validation errors |
| US-02 and US-03 Login and logout | Cookie login for active accounts, refresh revocation, expired cookies and loss of HLS access after logout |
| US-04 Password reset | Uniform response, one-time link, new login and rejection of the old session |
| US-05 Video dashboard | Ready-only results, descending order, categories, JPEG thumbnails and cache invalidation |
| US-06 Playback | Playlist and segment MIME types plus 480p, 720p and 1080p, pause, seek and fullscreen in the course player |
| US-07 Legal pages and deployment | The local demo uses the supplied frontend separately. The course attribution and license are linked in the backend README. |
| Technical checks | All ten routes, Django REST Framework, PostgreSQL, Redis and real RQ confirmed. 172 tests passed with 99% reported coverage. Ruff, migration checks and the Windows Docker rebuild passed. |

## Refinements and scope

- P09a measured the production functions with a maximum of 14 implementation lines per function or method. The thumbnail URL helper lives next to the video API code outside the view module.
- Login, registration and password-request forms rendered at 390 and 1280 pixels without horizontal overflow. The supplied registration button stays enabled with empty fields. Client-side validation blocks the incomplete submission, and the backend validates required fields independently.
- The submission uses local HTTP and a separate course frontend. The course token response, local HTTP settings and the difference between regular logout and password-change revocation are recorded in the [security notes](development/security.md).
- The [test report](TESTING.md#recorded-results) distinguishes the automated results, the browser runs and the fresh Windows Docker checkout.
