# Requirements

[Planning overview](00_START.plan.md)

## Functional requirements

| ID | Requirement | Acceptance criterion |
| --- | --- | --- |
| US-01 | Registration with email, password, and confirmation | Unique inactive account. Activation email with a frontend link. Activation precedes the first login. Errors use generic messages. |
| US-02 | Login | Valid credentials for an active account produce JWT cookies. Errors avoid identifying which credential was invalid. |
| US-03 | Logout | Revoke the refresh token and clear both cookies. The revoked token cannot renew access. |
| US-04 | Password reset | Use the same public response for known and unknown addresses. Send a responsive email with a valid one-time link. The new password replaces the previous one. |
| US-05 | Dashboard | Authenticated list of ready videos with ID, date, title, description, thumbnail URL, and genre, newest first. |
| US-06 | Playback | Authenticated VOD playlists and TS segments at 480p, 720p, and 1080p. The frontend can select and play each resolution. |
| US-07 | Legal information | Additional legal content applies to an independent deployment. The course submission uses the frontend locally. |

## Technical requirements

| ID | Requirement |
| --- | --- |
| T-01 | Run Python 3.12 in the container with Django 5.2 LTS and DRF. A separate frontend communicates over REST. |
| T-02 | Use PostgreSQL for application data and database integration tests. |
| T-03 | Use Redis to cache video metadata and Django RQ for long-running tasks. |
| T-04 | Use FFmpeg and FFprobe for HLS and thumbnails. |
| T-05 | Keep the course Docker files unchanged. The setup includes Nginx, Gunicorn, RQ, PostgreSQL, and Redis. |
| T-06 | Limit each function to 14 implementation lines and one responsibility. Tests and docstrings are excluded from the length check. |
| T-07 | Follow PEP 8, use `snake_case` for functions and choose clear names. Keep the project's own code free of unused code, commented-out code, and debug prints. |
| T-08 | Views handle requests and responses. Services implement business logic, and suitable `utils.py` or `functions.py` modules hold helpers. |
| T-09 | Provide a useful README and technical documentation. Keep secrets local and use example configuration without valid credentials. |
| T-10 | Use TDD and Ruff. Achieve at least 95% line coverage, aim for 100%, and record branch coverage. |
| T-11 | Work through the official Django email, FFmpeg and HLS, and RQ documentation. |

## Interview decisions

- Django Admin manages categories and videos. The public API keeps the course endpoint scope.
- Source files must be MP4 at 1080p or higher. Preserve native resolution and settle the definition for unusual aspect ratios before implementation.
- Require authentication for video file access. Thumbnails are public.
- Use IONOS SMTP for real delivery, the console backend for local acceptance without credentials, and Django's in-memory backend for tests.
- Use `Pending`, `Processing`, `Ready`, and `Failed` states. Handle failures and allow eligible videos to be processed again in Admin.
- Keep the demo local and use video content with appropriate usage rights.

## Scope

The supplied frontend provides the responsive UI and player controls for verification. The backend scope follows the documented API. Frontend redesign, payments, user profiles, recommendations, live streaming, an additional adaptive master playlist endpoint, and legal pages for a public deployment are outside the course scope.
