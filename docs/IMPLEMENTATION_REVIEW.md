# Implementation review

[README](../README.md) · [Test results](development/test_results.md) · [Local demo](DEMO_FLOW.md)

## Course requirements

| Requirement | Implementation and evidence |
| --- | --- |
| Registration and activation | Django creates an inactive account and RQ sends the activation link. PostgreSQL enforces case-insensitive email uniqueness. P04c verified IONOS delivery. P08b repeated the full link flow with a local STARTTLS receiver. |
| Login and logout | The API issues HttpOnly cookies for an active account with valid credentials. Logout expires both cookies and revokes the presented refresh token. P08a verified the course frontend flow and the loss of HLS access after logout. |
| Password reset | The API responds uniformly to valid email addresses. Reset links are single-use and expire after one hour. The password change invalidates prior API tokens. P08b verified the mail link and login with the new password. |
| Video dashboard | Authenticated viewers receive ready videos ordered newest first, with categories and thumbnails. Redis caches the catalogue. P07a and P07b cover ordering and cache invalidation. P08a verified the dashboard. |
| HLS playback | A real RQ worker used FFmpeg to create three resolutions and a thumbnail from an Admin upload. P08a verified 480p, 720p, 1080p, pause, seeking and fullscreen in the course frontend. The source MP4 stays in private storage. |
| Legal pages and deployment | The submission is the backend GitHub repository. The course frontend is run separately for the local demo. The README identifies the supplied materials and links their license. |
| Code and tests | Ruff, the Django system check and the migration check passed. The acceptance review measured at most 14 implementation lines per production function or method, excluding docstrings, tests and migrations. |
| Framework and infrastructure | Django REST Framework serves all ten endpoints. PostgreSQL, Redis and an actual RQ worker were verified. The seven provided Docker setup files match the course import. |

## Scope and open checks

- The fresh-source Linux run used the original backend entrypoint, fresh data
  stores and Nginx. Compose configuration validation passed. A Docker Desktop
  rebuild of the final code from a fresh checkout remains to be confirmed.
- Login, registration and password-request forms rendered at 390 and 1280 pixels
  without horizontal overflow. The supplied registration button stays enabled
  with empty fields. Client-side validation blocks the incomplete submission,
  and the backend validates required fields independently.
- Public hosting is outside the course submission. The [security notes](development/security.md)
  record the local HTTP setup and the limits of the documented API contract.

The [API contract](../plan/04_API_VERTRAG.plan.md) maps all routes, request
bodies and status codes. The [architecture](../plan/02_ARCHITEKTUR.plan.md),
[data model](../plan/03_DATENMODELL.plan.md), [email](../plan/06_EMAIL.plan.md),
[video](../plan/07_VIDEO_HLS.plan.md) and [queue](../plan/08_REDIS_RQ.plan.md)
plans describe their implementation. Decisions and remaining findings are
tracked in the [decision log](development/decisions.md) and [issues](development/issues.md).
