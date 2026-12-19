# Architecture

Videoflix handles account and playback requests in Django. A Redis-backed RQ worker delivers account mail, encodes uploaded video and removes media after deletion.

[README](../README.md#project-documentation) · [Data model](DATA_MODEL.md) · [Background tasks](BACKGROUND_TASKS.md)

## Table of Contents

- [Components](#components)
- [Request flow](#request-flow)
- [Upload and publication](#upload-and-publication)
- [Persistence and runtime](#persistence-and-runtime)

## Components

| Component | Responsibility |
| --- | --- |
| [Nginx](../nginx.conf) | Proxies HTTP to Django and serves Django static assets and public thumbnails |
| [core](../core/settings.py) | Routing, PostgreSQL, Redis, the worker and separate public and private storage |
| [auth_app](../auth_app/api/views.py) | Registration, activation, cookies, password reset and coordination with the email worker |
| [video_app](../video_app/api/views.py) | Ready-video catalogue and authenticated playlist and segment responses |
| [Django Admin](../video_app/admin.py) | Category and video management, source validation, retries and individual deletion |
| [Video worker and jobs](../video_app/tasks.py) | Claims a conversion, runs FFmpeg and publishes the results before marking the video ready |
| [Course Compose setup](../docker-compose.yml) | Runs Nginx, backend, PostgreSQL and Redis. Gunicorn and the RQ worker share the backend container. |

## Request flow

The course frontend runs on port `5500` and uses Nginx on port `8000`. Django REST Framework routes the request and applies the relevant origin or cookie check. PostgreSQL holds account state and video metadata. The catalogue can use cached metadata, while playlists and segments go through Django's authenticated file handlers. See the [API reference](API_REFERENCE.md) and [authentication guide](AUTH_AND_PERMISSIONS.md).

## Upload and publication

```mermaid
flowchart TD
  A[Admin validates MP4] --> B[Save pending video and source]
  B --> C[Commit and enqueue conversion]
  C --> D[RQ worker encodes and checks files]
  D --> E[Publish files and mark ready]
  D --> F[Record failure or retry]
  E --> G[Expose catalogue and playback]
```

The job claims its processing ID before starting FFmpeg. Conversion runs outside the publish transaction. The publish step locks the video row and checks that the same attempt is still current. The worker invalidates cached catalogue metadata after committing `ready`. See [video processing](VIDEO_PROCESSING.md) and [job recovery](BACKGROUND_TASKS.md#video-conversion-and-cleanup).

## Persistence and runtime

- PostgreSQL stores users, Django sessions, refresh-token records, categories and video metadata.
- Redis keeps queue state and catalogue cache entries in separate logical databases. PostgreSQL remains the source of catalogue data.
- Original MP4s and HLS data live in `protected_media/` inside the project bind mount. The `media` volume holds public thumbnails. Nginx serves the thumbnail directory through `/media/`.
- The entrypoint collects static files, applies migrations, creates the local admin on first start and launches the two backend processes. The browser retains the navigation and player controls provided by the course frontend.

See the [architecture plan](../plan/02_ARCHITEKTUR.plan.md), [development process](../process.md) and [local demo](DEMO_FLOW.md).
