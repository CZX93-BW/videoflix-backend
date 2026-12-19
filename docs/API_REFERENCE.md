# API reference

All ten routes are served through Nginx at `http://127.0.0.1:8000`. Nginx also serves the thumbnail URLs returned by the catalogue.

[README](../README.md#project-documentation) · [Authentication](AUTH_AND_PERMISSIONS.md) · [Video processing](VIDEO_PROCESSING.md)

## Table of Contents

- [Request rules](#request-rules)
- [Accounts](#accounts)
  - [Register](#register)
  - [Activate](#activate)
  - [Login](#login)
  - [Refresh and logout](#refresh-and-logout)
  - [Request and confirm a password reset](#request-and-confirm-a-password-reset)
- [Video list](#video-list)
- [HLS playback](#hls-playback)
- [Error responses](#error-responses)

## Request rules

Send `Content-Type: application/json` for POST requests with a body. Every account POST requires the configured `Origin`, including requests from Postman or another HTTP client. Use `Origin: http://127.0.0.1:5500` with the supplied local configuration. The frontend sends cookies with requests. A direct HTTP client should keep the cookies returned by login. Authentication and video API responses use `Cache-Control` with `no-store`.

## Accounts

| Method | Path | Successful result |
| --- | --- | --- |
| POST | `/api/register/` | `201` with the account ID, email and demonstration activation token |
| GET | `/api/activate/{uidb64}/{token}/` | `200` with the activation message |
| POST | `/api/login/` | `200` with account details and both cookies |
| POST | `/api/token/refresh/` | `200` with a new access cookie and the `access` response field |
| POST | `/api/logout/` | `200` and both cookies expire |
| POST | `/api/password_reset/` | `200` with the acknowledgement for a valid address |
| POST | `/api/password_confirm/{uidb64}/{token}/` | `200` with confirmation of the password change |

### Register

```json
{
  "email": "viewer@example.test",
  "password": "Replace-with-a-local-test-password",
  "confirmed_password": "Replace-with-a-local-test-password"
}
```

```json
{
  "user": { "id": 1, "email": "viewer@example.test" },
  "token": "<activation-token>"
}
```

The account starts inactive. The response carries the activation token required by the course contract, and the worker sends the link. Invalid registration data and duplicate addresses use the same `400` detail. A queue failure returns `503` after the inactive account has been saved. See [activation recovery](EMAIL_SERVICE.md#activation-recovery).

### Activate

Use the `uidb64` and token from the email link. The frontend reads the link parameters and calls the API route. The response is `{"message":"Account successfully activated."}`. Missing eligibility, an expired token or a previously used link produces `400`.

### Login

Send `email` and `password`. On success, the response sets `access_token` and `refresh_token` and returns:

```json
{
  "detail": "Login successful",
  "user": { "id": 1, "username": "viewer@example.test" }
}
```

`user.username` contains the email to match the supplied frontend. Bad credentials and inactive accounts return `401` with the same detail.

### Refresh and logout

Send an empty POST with the refresh cookie. On refresh, the response is `{"detail":"Token refreshed","access":"<access-token>"}` and sets the new access cookie. A missing refresh cookie returns `400`. An invalid or expired cookie returns `401`.

Logout revokes the presented refresh token. A missing or invalid refresh cookie returns `400`. Both cookies are expired on the permitted origin in either case. See [cookie lifecycle](AUTH_AND_PERMISSIONS.md#refresh-logout-and-password-changes).

### Request and confirm a password reset

Send `{"email":"viewer@example.test"}` to the reset route. Valid addresses receive `{"detail":"An email has been sent to reset your password."}`. Delivery is queued only for an eligible account. Invalid addresses return `400`.

For confirmation, use the `uidb64` and token from the link and send:

```json
{
  "new_password": "Replace-with-a-new-local-test-password",
  "confirm_password": "Replace-with-a-new-local-test-password"
}
```

The successful response is `{"detail":"Your Password has been successfully reset."}`. Invalid data, mismatched passwords and invalid or expired links return `400`. Sign in again after changing the password.

## Video list

`GET /api/video/` requires the access cookie. It returns a JSON array of ready videos, ordered by descending creation time and then descending ID. Earlier-stage and failed videos remain in Admin. An empty catalogue returns `[]`.

```json
[
  {
    "id": 1,
    "created_at": "2026-12-19T10:00:00Z",
    "title": "Demo clip",
    "description": "A short test clip.",
    "thumbnail_url": "http://127.0.0.1:8000/media/thumbnails/1.jpg",
    "category": "Demo"
  }
]
```

The thumbnail URL uses the host of the current request. A database error during catalogue loading returns `500` with a generic detail. See [catalogue caching](BACKGROUND_TASKS.md#catalogue-cache).

## HLS playback

Both endpoints require the access cookie and a ready video. Available resolutions are `480p`, `720p` and `1080p`.

| Method | Path | Content-Type on success |
| --- | --- | --- |
| GET | `/api/video/{movie_id}/{resolution}/index.m3u8` | `application/vnd.apple.mpegurl` |
| GET | `/api/video/{movie_id}/{resolution}/{segment}/` | `video/MP2T` |

For example, `/api/video/1/720p/index.m3u8` can reference relative segment `000.ts/`, which resolves to `/api/video/1/720p/000.ts/`. Preserve the trailing slash on the segment route. Missing, invalid or unavailable video output returns `404` to authenticated callers.

## Error responses

| Status | Typical cause |
| --- | --- |
| `400` | Invalid registration, activation or reset input, or a missing refresh cookie |
| `401` | Bad login, missing or rejected access cookie, or an invalid refresh request |
| `403` | An account POST omitted the configured origin or used an unlisted origin |
| `404` | The requested playlist or segment is unavailable |
| `500` | Database failure while loading the catalogue |
| `503` | Activation email could not be queued after account creation |

The German [API contract plan](../plan/04_API_VERTRAG.plan.md) records the course examples and status-code decisions. The implementation is in the [account views](../auth_app/api/views.py) and [video views](../video_app/api/views.py).
