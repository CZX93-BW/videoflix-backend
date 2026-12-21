# Acceptance and documentation

[Planning overview](00_START.plan.md)

## Functional acceptance

- [x] US-01: Backend registration, inactive account, mail design, and complete activation workflow.
- [x] US-02: An active account can sign in. The endpoint rejects invalid credentials and inactive accounts.
- [x] US-03: Logout, cookie expiry, and revocation of the presented refresh token.
- [x] US-04: Uniform reset response, one-time link, and successful login with the new password.
- [x] US-05: Authenticated video list in the course frontend with genres, thumbnails, and descending order.
- [x] US-06: 480p, 720p, and 1080p playback, pause, seek, and fullscreen in the course frontend.
- [x] US-07: Local submission scope and separation from the course frontend documented.
- [x] All ten endpoints checked against the documented responses, status codes, permissions, and MIME types.

The [implementation review](../docs/IMPLEMENTATION_REVIEW.md) also records the observed behavior of the supplied registration form.

## Technical acceptance

- [x] Original course Docker files, valid Compose configuration, and component startup with fresh source and a new `.env` verified.
- [x] Fresh build, startup, and Admin login with Docker Desktop on Windows confirmed at `c57d2ae`.
- [x] PostgreSQL, Redis caching, and real RQ background processing demonstrated.
- [x] FFmpeg converts a real test file. Admin upload and retry verified.
- [x] Private video files stay outside Nginx's public media path.
- [x] RQ failures, timeouts, and cleanup checked. Security boundaries documented.
- [x] The 95% minimum line coverage was met. Branch coverage is recorded in the test log.
- [x] Ruff, Django system checks, migrations, and function length checked.
- [x] Fresh GitHub source excludes `.env`, private media, and the frontend. `.env.example` contains blank secret fields.
- [x] Django email and FFmpeg documentation applied in practice.
- [x] Course assets identified in the README, with the learning license and attribution included.

## Documentation structure

The English README follows the Quizzly layout with a centered title and stack, a table of contents, features and stack, requirements, quickstarts for Windows CMD, Linux, and macOS, local configuration, startup, frontend and demo, API endpoints, development approach, quality assurance, project documentation, troubleshooting, and scope. List supported features and versions with recorded evidence. Identify any platforms where the clean-start procedure still needs verification.

The [documentation index](../README.md#project-documentation) links twelve technical guides in the style of Quizzly and Coderr. Architecture, the data model, authentication, the API, testing, and design decisions have dedicated pages. Email, HLS, and background jobs cover Videoflix-specific workflows. The [demo guide](../docs/DEMO_FLOW.md) explains the clean start and local walkthrough. The [implementation review](../docs/IMPLEMENTATION_REVIEW.md) maps course requirements to evidence. The [process record](../process.md) keeps the development chronology.
