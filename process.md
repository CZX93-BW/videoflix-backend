# Videoflix – Project History

[Planning overview](plan/00_START.plan.md)

## 7 December 2026 – Project kickoff and planning

The checklist and the ten API endpoints form the basis of the project. The official frontend was reviewed for authentication, email links, HLS playback and video metadata. The Docker template provides Python 3.12, FFmpeg, Gunicorn, PostgreSQL, Redis and Nginx. The RQ worker starts in the backend container.

The eight interview sections were agreed on and the specifications were approved. Gaps in the technical contract and risks were recorded separately. During the review, the initial user migration was assigned to P01 so the entrypoint script would use the correct model from the start. The activation email was assigned to P02. Keeping private data out of the Docker build context remains a separate check. Local implementation begins with the P01 subpackages.

## 7 December 2026 – Local repository and GitHub

The project directory was created and Git was initialized on `main`. The `.gitignore` is tracked. The public repository is configured as `origin`, and `main` tracks `origin/main`. The local repository and GitHub are in sync.

[Backend repository](https://github.com/CZX93-BW/videoflix-backend)

## 7 December 2026 – P01a, project foundation and planning

The first subpackage adds the approved specifications and development notes. The README describes the current state. P01b adds Django and the user model, and P01c adds Docker and its services. P01a was applied and committed locally.

## 7 December 2026 – P01b, Django and user model

The Django project and authentication app are in place. The custom user model is part of the initial migration. The manager normalizes email addresses and supports superuser creation through the course template. Django admin uses the username. PostgreSQL enforces unique email addresses.

All 19 component tests passed. Line coverage was 100% and branch coverage was 91.7%. The [test report](docs/development/test_results.md) lists the checks that ran. P01b was applied locally and pushed to GitHub. The full Docker startup follows in P01c.

## 8 December 2026 – P01c, Docker setup

The seven files from the Docker course material were copied at the documented revision. The README explains configuration and startup on Windows, Linux and macOS. The entrypoint script is executable for use with the bind mount.

The component checks covered superuser creation, admin login, static files, the Redis cache and an actual RQ job. The package was applied locally and `.env` was configured. The first startup attempt failed because the Docker Engine was still unavailable. Once the engine started, the build, migrations, static file setup and admin login succeeded on Windows.

All 19 local tests passed with 100% line coverage and 91.7% branch coverage. The system check, migration check and Ruff checks passed. After running `down` and `up` with the volumes retained, the entrypoint recognized the existing admin account. The same credentials worked again, and Gunicorn and RQ restarted successfully. P01 is implemented and verified locally.

## 10 December 2026 – P02a, account activation

P01c was pushed to GitHub in three commits through `515d8ac`. P02 is split into account activation, activation email and registration.

The activation endpoint checks the signed link, its 24-hour validity period and whether the account is inactive. The check and state change run in a transaction with a row lock. This lets two concurrent requests activate the account only once. The tests also confirm generic error responses, preservation of passwords and permissions, and the absence of login cookies.

After the red phase with the endpoint still missing, all 31 tests passed against PostgreSQL. Line coverage was 100%. The system check, migration check and Ruff checks passed. P02a was then applied locally. All 31 tests passed in 2.424 seconds in the Windows Docker setup. Line coverage stayed at 100%, with 92.9% branch coverage. The system check, migration check and Ruff checks also passed. Email delivery and registration follow in the next subpackages.

## 11 December 2026 – P02b, activation email

GitHub revision `7e9f573`, with account activation completed, was the starting point. The email tests were written before the delivery code. The first run failed because the email module was missing. The HTML and plain-text templates, embedded course logo, frontend link and RQ job were then added. The course license is included with attribution.

The job checks the account and original token immediately before sending. Temporary SMTP failures can be retried up to three times. Permanent errors end the job. The job is enqueued through the existing on-commit mechanism. The tests also cover actual Redis jobs and RQ workers that fork. Results are in the test log. Local verification on Windows with Docker Desktop confirmed that all 48 tests passed in 5.390 seconds. The system check, migration check and Ruff checks passed. Registration follows in P02c. Delivery through IONOS is verified in P04.

## 11 December 2026 – P02c, registration

P02b was pushed to GitHub through `15dcb9a`, including the implementation and local test results. P02c adds `POST /api/register/`. The endpoint validates the email address and password. PostgreSQL enforces unique email addresses. The new account remains inactive until activation. The queue job and HTTP 201 response receive the same token.

The endpoint checks the exact origin before registering the account. If Redis becomes unavailable after the commit, the endpoint returns HTTP 503 and logs the account ID so an admin can resend the email. The test log records the queue check and the flow from the link through activation. All 58 tests passed in 7.261 seconds on Windows with Docker Desktop. The system check, migration check and Ruff checks passed. The browser test with the course frontend is still pending.

## 11 December 2026 – P03a, login

P02c is on GitHub through `bb4cc14`, including the local test results. P03a adds `POST /api/login/`. The endpoint validates the email address and password, then issues the token pair in HttpOnly cookies for an active account. The JSON response contains the documented account fields. Login reuses the origin check from registration.

Automated tests cover login, both cookie lifetimes and consistent error responses. All 65 tests passed in 8.798 seconds on Windows with Docker Desktop. The system check, migration check and Ruff checks passed. Token refresh, access cookie validation and logout are implemented in separate subpackages.

## 11 December 2026 – P03b, token refresh and access cookie

P03a is on GitHub through `178cb29`, including the local test results. P03b adds a refresh POST with an origin check. A valid refresh renews only the access cookie. The endpoint rejects inactive or deleted accounts and revoked tokens. Protected DRF views use the access cookie. The integration test covers login, access cookie expiry and successful access after refresh. All 73 tests passed in 9.432 seconds on Windows with Docker Desktop. The system check, migration check and Ruff checks passed. Logout follows in P03c.

## 12 December 2026 – P03c, logout

P03b is on GitHub through `97ea01b`, including the local test results. P03c adds logout with an origin check and reuses the login cookie attributes. A successful logout revokes the refresh token on the server. Both cookies expire even when the refresh token is missing or invalid. The integration test covers the flow from login until the revoked refresh token is rejected. All 79 tests passed in 10.115 seconds on Windows with Docker Desktop. The system check, migration check and Ruff checks passed. The browser test is still pending. P04 adds password reset.

## 12 December 2026 – P04a, password reset confirmation

P03c is on GitHub through `9fa2024`, including the local test results. P04a adds password reset confirmation with a Django token valid for one hour. A row lock prevents two concurrent requests from changing the password twice. The endpoint reuses the origin check and runs the new password through Django's validators. All 88 tests passed in 10.558 seconds on Windows with Docker Desktop. The system check, migration check and Ruff checks passed. Reset requests and email delivery follow in P04b.

## 12 December 2026 – P04b, reset request and email

P04a is on GitHub through `287e1ab`, including the local test results. P04b adds the reset request and HTML and plain-text emails. The public response stays the same when the account is missing or Redis cannot accept the job. The worker checks the original token before delivery. The integration test follows a job stored in Redis through to a password change. All 96 tests passed in 11.197 seconds on Windows with Docker Desktop. The system check, migration check and Ruff checks passed. Delivery to an actual IONOS mailbox and the browser test follow in P04c.

## 14 December 2026 – P04c, email integration

P04b is on GitHub through `edea941`. Activation and password reset worked in the course frontend with the console email backend. Login then accepted the new password. IONOS rejected the first SMTP attempt with a 535 response because the username was still a placeholder. The test email arrived after the local configuration was corrected. Activation and login with the IONOS test account succeeded, as did login after the reset. Email rendering on narrow screens remains an open acceptance check.

## 14 December 2026 – P05a, video data model

P04c is on GitHub through `b78e5cf`. P05a adds the initial migration for categories and video metadata. The tests cover the status values, protection against deleting categories in use and sorting when creation dates match. The migration was applied on Windows with Docker Desktop. All 101 tests passed in 11.497 seconds. The migration check and Ruff checks passed. File fields and upload validation follow in P05b. Admin uploads follow in P05c.

## 14 December 2026 – P05b, video files

P05a is on GitHub through `692941c`. P05b defines private paths for source files and public paths for thumbnails. FFprobe validation accounts for rotation and limits MP4 sources to 250 MiB and five minutes. The migration and all 113 tests passed in the component run. Synthetic videos verified FFprobe validation. The migration was also applied locally on Windows. All 113 tests passed in 11.489 seconds. The migration check and Ruff checks passed. P05c connects validation to Django admin.

## 14 December 2026 – P05c, video uploads in Django admin

P05b is on GitHub through `5bf5a39`. Admin users can create categories and save MP4 sources with metadata. The form validates the file with FFprobe. Successful uploads store the source in private storage and leave the video status at Pending. The local browser test confirmed category management, a valid 1080p upload and rejection of a 720p file. All 121 tests passed in 13.243 seconds on Windows. The migration check and Ruff checks also passed. P06 adds conversion and file cleanup.

## 14 December 2026 – P06a, HLS conversion

P05c is on GitHub through `3a4cc8b`. P06a generates 480p, 720p and 1080p HLS output and a JPEG in a fresh private working directory. Synthetic files verify segment boundaries, orientation and the optional audio track. FFmpeg errors and incomplete outputs trigger cleanup of the working directory. The test video produced all three variants and the JPEG in the local Windows Docker setup. All 130 tests passed in 13.361 seconds. The migration check and Ruff checks passed. RQ integration follows in P06b.

## 14 December 2026 – P06b, video processing with RQ

P06a is on GitHub through `a17d8ed`. New source files are queued in the `default` queue after commit. Existing Pending sources can be queued by saving them in Django admin. The UUID prevents outdated jobs from changing status or outputs. The worker publishes the verified HLS files and JPEG before setting the status to Ready. Enqueue and processing failures are shown as Failed. The original MP4 is retained for retries. After applying the migration locally and restarting the backend container, saving the existing test video in Django admin moved it to Ready. All 141 tests passed in 14.649 seconds. The migration check and Ruff checks passed. P06c adds retries in Django admin and cleanup on deletion.

## 14 December 2026 – P06c, retries and file cleanup

P06b is on GitHub through `6497e06`. Admin users can requeue failed videos and Pending videos without an active job using a new identifier. When deleting one video, the row lock prevents a conflict with its processing job. The cleanup job removes the source, HLS files and thumbnail after commit. If Redis is unavailable at that point, cleanup runs locally after commit. In the Windows Docker setup, a separate test video returned to Ready after a simulated Failed status. Deletion removed its private video directory and thumbnail. All 149 tests passed in 16.822 seconds. The migration check and Ruff checks passed.

## 14 December 2026 – P07a, video list

P06c is on GitHub through `3bce417`. The video API lists ready videos after login. A single database query loads the video metadata with the category name. The serializer returns the absolute URL of the public thumbnail. The tests cover authentication, the response format, the Ready filter and sorting. The test video appeared with its title and thumbnail in the Test category in the course frontend. All 156 tests passed in 17.312 seconds locally on Windows. The migration check and Ruff checks passed. Caching and streaming follow in P07b and P07c.

## 14 December 2026 – P07b, Redis cache

P07a is on GitHub through `5b4894c`. Redis caches metadata for ready videos for 900 seconds. The thumbnail host is added separately for each response. Committed changes to videos or categories advance the cache generation. The tests cover cache hits, fallback to PostgreSQL, rollback and invalidation during a cache fill. All 165 tests passed locally on Windows in 18.234 seconds with 99% coverage. The migration check and Ruff checks passed. The local commits are `6effa48` and `a1f33b3`.

## 15 December 2026 – P07c, protected HLS delivery

The video API checks the access cookie on every playlist and segment request. The API serves ready videos at the three supported resolutions. Playlist responses add a trailing slash to the segment URLs so previously converted videos also work with the course frontend. The API streams segments from the private directory and closes each file after delivery. All 171 tests passed locally on Windows in 18.708 seconds with 99% coverage. The migration check and Ruff checks passed. Playback in the course frontend was verified in P08a.

## 15 December 2026 – P08a, playback integration

The local P07c commits are `a4dfca8` and `eb4d1a3`. In an isolated Linux run, a synthetic MP4 clip was uploaded to Django admin through Nginx. An actual RQ worker converted it with FFmpeg. The unmodified course frontend displayed the thumbnail and played 480p, 720p and 1080p in the browser. Pause, seeking and full-screen playback worked. Logout cleared both cookies. The playlist endpoint then returned HTTP 401.

## 15 December 2026 – P08b, SMTP integration and security review

The local P08a results are recorded in `d2e17a3`. The Linux test used a local STARTTLS receiver and an actual RQ worker. Both email links worked in the course frontend. The IONOS results are recorded in P04c. SimpleJWT now checks whether the password has changed on protected requests and token refresh. After a password reset, the user must log in again. All 172 tests passed in 18.757 seconds with 99% coverage in the Windows Docker setup. The migration check and Ruff checks passed.

## 16 December 2026 – P09a, submission preparation

The fresh source checkout came from GitHub commit `51d3103`. The entrypoint created the admin account with a new `.env` and an empty database. The admin account persisted after restarting the backend and PostgreSQL. The Redis cache, RQ, Nginx and the test suite were checked. The thumbnail helper now lives in `video_app/api/functions.py`. The README links to the course checklist review and the demo guide.

## 19 December 2026 – P09b, Windows Docker rebuild

A fresh local checkout of `c57d2ae` built and started successfully on Windows with Docker Desktop. Login succeeded with the admin account configured for that run. This completed the technical acceptance test.

## 19 December 2026 – Final documentation

The README and technical guides follow the structure of the existing Quizzly and Coderr repositories. The README connects the setup, frontend, API and verification commands to the [documentation index](README.md#project-documentation). Separate guides explain email, HLS and background jobs. The [testing overview](docs/TESTING.md) covers automated tests, browser integration and Docker acceptance as separate activities. The final review follows.
