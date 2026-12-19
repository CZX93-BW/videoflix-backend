# Local demo flow

The demo follows one video from Admin upload to playback and checks the account flows in the supplied frontend.

[README](../README.md#project-documentation) · [Testing](TESTING.md) · [Implementation review](IMPLEMENTATION_REVIEW.md)

## Table of Contents

- [Preparation](#preparation)
- [Registration and activation](#registration-and-activation)
- [Upload and playback](#upload-and-playback)
- [Password reset and logout](#password-reset-and-logout)
- [First start from a clean checkout](#first-start-from-a-clean-checkout)
- [Recorded outcome](#recorded-outcome)

## Preparation

1. Start the Docker backend and keep the course frontend running on `http://127.0.0.1:5500`. Use the same host name for both applications. See [backend setup](../README.md#quickstart) and [frontend commands](../README.md#frontend-and-demo).
2. Prepare a short MP4 with at least 1080 pixels of visible height. The project limit is five minutes and 250 MiB. Use a synthetic or otherwise permitted clip.
3. For a self-contained demo, use the console email backend. Read the full links from `docker compose logs backend` and keep them private. See [mail settings](EMAIL_SERVICE.md#local-and-smtp-configuration).

## Registration and activation

1. Open the [registration page](http://127.0.0.1:5500/pages/auth/register.html) and register a test email with matching passwords.
2. Open the activation link printed by the worker. The frontend calls the activation endpoint and redirects to login.
3. Sign in with the email. The catalogue displays ready videos. An empty catalogue is expected before uploading the first clip.

## Upload and playback

1. Sign in to [Django Admin](http://127.0.0.1:8000/admin/) with the local Admin username. Create a category in **Video app** and add the MP4, title and description.
2. Wait for the worker to change the state from `Pending` through `Processing` to `Ready`. Check the backend logs if it reaches `Failed`.
3. Open or reload the video dashboard. Check the category and JPEG thumbnail, then start playback.
4. Switch between 480p, 720p and 1080p, pause, seek and enter fullscreen. In the browser's Network panel, inspect a playlist and its segment requests. See [expected URLs and types](API_REFERENCE.md#hls-playback).

## Password reset and logout

1. Log out and confirm that the frontend returns to login. A playlist requested without the login cookies returns `401`.
2. Use **Forgot password?** and open the link from the worker log. Set a new password and sign in with it.
3. To verify session revocation after a password change, keep a previously authenticated browser session for the test account open while changing its password. The old session must sign in again before viewing protected video.

## First start from a clean checkout

Use a new directory and the revision intended for submission. If a local Videoflix stack is already using the fixed container names and port 8000, run `docker compose down` in its own checkout before starting the new one. The existing named volumes remain available. To verify an unpublished commit, clone from the local repository path in place of the GitHub URL.

```cmd
git clone https://github.com/CZX93-BW/videoflix-backend.git videoflix-abnahme
cd videoflix-abnahme
copy .env.example .env
notepad .env
```

Use separate values for `SECRET_KEY`, `DB_PASSWORD` and `DJANGO_SUPERUSER_PASSWORD`. Keeping the Compose project name below gives the run its own named volumes.

```cmd
docker compose -p videoflix-abnahme config --quiet
docker compose -p videoflix-abnahme build --no-cache
docker compose -p videoflix-abnahme up -d
docker compose -p videoflix-abnahme ps
docker compose -p videoflix-abnahme logs --tail=80 backend
```

Sign in to Django Admin with the values from the new `.env`. Run the [quality checks](TESTING.md#commands) with `-p videoflix-abnahme` after `docker compose` if you also want to repeat the suite in this clean project. When finished, `docker compose -p videoflix-abnahme down` stops the test stack and keeps its dedicated volumes.

## Recorded outcome

P08a recorded the upload, playlist and segment requests, all three playback resolutions and logout in the course frontend. P08b verified activation and reset via the local STARTTLS receiver. P09b confirmed the Windows Docker rebuild, startup and Admin login from a fresh checkout. See the [recorded results](TESTING.md#recorded-results).
