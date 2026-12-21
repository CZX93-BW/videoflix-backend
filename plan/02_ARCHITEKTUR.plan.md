# Architecture

[Planning overview](00_START.plan.md)

## Runtime

```mermaid
flowchart TD
  F["Frontend on port 5500"] --> N["Nginx on port 8000"]
  N --> B["Django and Gunicorn"]
  N --> M["Public thumbnails and static files"]
  B --> P[(PostgreSQL)]
  B --> R[("Redis cache and queue")]
  R --> W["RQ worker in the backend container"]
  W --> P
  W --> V["FFmpeg and private storage"]
  W --> S[SMTP]
  B --> V
```

Nginx forwards API requests to Django. The worker runs in the same container as Gunicorn. Redis and PostgreSQL run as separate services. The frontend uses the supplied API base URL `http://127.0.0.1:8000/api/`.

## Planned application structure

```text
core/                      # Settings, URLs, WSGI, shared protection logic
auth_app/
    api/                   # URLs, serializers, views, cookie authentication
    services/              # Account, token, and email workflows
    templates/auth_app/    # HTML and plain-text email templates
    tests/
video_app/
    api/                   # URLs, serializers, views
    services/              # Upload, storage, conversion, cache, and jobs
    tests/
protected_media/           # Local private media excluded from Git
media/                     # Public thumbnails excluded from Git
plan/                      # Specifications
docs/                      # Development and technical documentation
```

Models, Admin configuration, and migrations belong to their respective Django apps. Keep small reusable helpers in modules that serve the same purpose. The final module boundaries can evolve with the tests.

## Request and job boundaries

- Serializers validate inputs. Services perform domain changes. Views generate responses.
- Registration and reset requests create or validate the required database state. RQ handles SMTP after commit.
- Admin validates the upload. The backend then stores the source and queues a job for background conversion.
- The worker processes the video, verifies the full output, and publishes it as `Ready`.
- The video list checks JWT authentication before the cache lookup. Redis holds shared metadata. The response builds host-dependent thumbnail URLs for each request.
- After authorization, the API serves the playlist and streams the segment from protected storage.

## Course setup constraints

The supplied Nginx configuration serves `/media/` publicly. Private storage belongs outside `MEDIA_ROOT`, at `/app/protected_media` on the existing bind mount. Check persistence and path permissions with the actual build. The entrypoint requires a `username` field. Django app names can differ from the examples in the Dockerfile comments.
