# Design decisions

These decisions reflect the implemented backend and the course frontend contract.

[README](../README.md#project-documentation) · [Implementation review](IMPLEMENTATION_REVIEW.md) · [Issues and solutions](ISSUES_AND_SOLUTIONS.md)

## Table of Contents

- [Keep the course runtime](#keep-the-course-runtime)
- [Separate viewer login from Admin](#separate-viewer-login-from-admin)
- [Deliver account mail and media through RQ](#deliver-account-mail-and-media-through-rq)
- [Publish complete video variants](#publish-complete-video-variants)
- [Protect video files and keep a public thumbnail](#protect-video-files-and-keep-a-public-thumbnail)
- [Cache only catalogue metadata](#cache-only-catalogue-metadata)
- [Keep the course frontend contract](#keep-the-course-frontend-contract)

## Keep the course runtime

Use the supplied Docker setup with PostgreSQL, Redis, Nginx and a backend image that installs FFmpeg. The README documents the local environment separately from the supplied template. That keeps the course entrypoint and container topology compatible with the submission. See [architecture](ARCHITECTURE.md#components).

## Separate viewer login from Admin

The frontend signs in with an email address. Django Admin uses the internal username and its own session. The API token lifetimes and cookie attributes match the local frontend setup. Blacklisting the current refresh token handles logout, and binding JWT validity to the password state invalidates previous tokens after a password change. See [authentication](AUTH_AND_PERMISSIONS.md).

## Deliver account mail and media through RQ

Both operations involve work outside ordinary request handling. This allows registration and reset to respond after recording or queueing the request, and the admin upload to report `pending` while FFmpeg runs. Jobs validate current database state before acting. See [background tasks](BACKGROUND_TASKS.md).

## Publish complete video variants

Generate a private set of outputs for each processing attempt and validate it before publication. A worker can publish only its own active generation. This keeps incomplete videos out of the catalogue and leaves the original source available for retry. See [video processing](VIDEO_PROCESSING.md#publication-and-playback).

## Protect video files and keep a public thumbnail

The dashboard consumes a regular thumbnail URL. Keep that JPEG public through Nginx and route playlist and segment requests through the authenticated Django API. Source files and HLS share a separate private storage directory. See [storage boundaries](DATA_MODEL.md#stored-and-temporary-data).

## Cache only catalogue metadata

Caching the sorted ready-video list avoids repeated database work. The response still uses the host of the current request for thumbnail links. Commit-based invalidation and a cache generation prevent an earlier reader from writing data into the new generation after an update. See [catalogue caching](BACKGROUND_TASKS.md#catalogue-cache).

## Keep the course frontend contract

The implementation keeps the documented activation and reset fields, `user.username` in the login response, all ten routes and the HLS segment slash. Local origin checks keep writes tied to the configured frontend. The course backend acceptance scope and known frontend behavior are documented in the [implementation review](IMPLEMENTATION_REVIEW.md). The [decision log](development/decisions.md) records the package-by-package rationale.
