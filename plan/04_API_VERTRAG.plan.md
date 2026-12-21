# API contract

[Planning overview](00_START.plan.md)

The base URL is `http://127.0.0.1:8000/api/`. Authentication endpoints and the video list use JSON. HLS uses text and binary file responses. The course contract specifies no rate limits. Public API POST requests require compatible origin protection. See the [authentication plan](05_AUTHENTIFIZIERUNG.plan.md).

## Endpoints

| ID | Method | Path | Access | Documented status codes |
| --- | --- | --- | --- | --- |
| API-01 | POST | `/api/register/` | Public | 201 |
| API-02 | GET | `/api/activate/<uidb64>/<token>/` | Public | 200, 400 |
| API-03 | POST | `/api/login/` | Public | 200 |
| API-04 | POST | `/api/logout/` | Refresh cookie | 200, 400 (missing) |
| API-05 | POST | `/api/token/refresh/` | Refresh cookie | 200, 400 (missing), 401 (invalid) |
| API-06 | POST | `/api/password_reset/` | Public | 200 |
| API-07 | POST | `/api/password_confirm/<uidb64>/<token>/` | Public | 200 |
| API-08 | GET | `/api/video/` | Access cookie | 200, 401, 500 |
| API-09 | GET | `/api/video/<int:movie_id>/<str:resolution>/index.m3u8` | Access cookie | 200, 404 |
| API-10 | GET | `/api/video/<int:movie_id>/<str:resolution>/<str:segment>/` | Access cookie | 200, 404 |

## API-01 – Register

**Request**

```json
{"email":"user@example.com","password":"securepassword","confirmed_password":"securepassword"}
```

**201 response**

```json
{"user":{"id":1,"email":"user@example.com"},"token":"activation_token"}
```

Registration creates an inactive account and queues the activation email. The documented `token` contains the activation token. The security risk of returning it remains recorded. Registration leaves the user unauthenticated. P02c checks the origin against `CORS_ALLOWED_ORIGINS`. Missing or disallowed origins return 403. Invalid JSON and duplicate accounts return 400 with `{"detail":"Invalid registration data."}`. If Redis fails while enqueueing, the endpoint returns 503 with `{"detail":"Activation email could not be queued."}`. The inactive account remains available for an administrator to recover.

## API-02 – Activate

Send a GET request with the Base64 user ID and activation token in the URL. A successful response contains the following body.

```json
{"message":"Account successfully activated."}
```

Invalid, expired, and previously used links return 400 with a generic message.

## API-03 – Login

**Request**

```json
{"email":"user@example.com","password":"securepassword"}
```

**200 response with `access_token` and `refresh_token` cookies**

```json
{"detail":"Login successful","user":{"id":1,"username":"user@example.com"}}
```

The JSON field `username` contains the email address to match the course contract. Login delivers both JWTs through cookies. P03a uses the same origin check as registration. Incorrect or invalid credentials and inactive accounts return 401 with `{"detail":"Invalid email or password."}`. A disallowed origin returns 403 before checking the password.

## API-04 – Logout

Send an empty POST request. Logout revokes the refresh token and clears both cookies.

**200 response**

```json
{"detail":"Logout successful! All tokens will be deleted. Refresh token is now invalid."}
```

Logout requires the same allowed origin as login. A missing or empty refresh cookie returns 400 with `{"detail":"Refresh token missing."}`. An invalid, expired, or revoked refresh token returns 400 with `{"detail":"Invalid or expired refresh token."}`. Both cookies are cleared in these failure cases. A disallowed origin returns 403 before the endpoint revokes the token or clears the cookies. Logout can proceed with an expired access cookie.

## API-05 – Refresh

Send an empty POST request. A valid refresh cookie produces a new access cookie.

**200 response**

```json
{"detail":"Token refreshed","access":"new_access_token"}
```

Refresh requires the same allowed origin as login. The endpoint reads the token only from `refresh_token`. A missing or empty cookie returns 400. An invalid, expired, or revoked token returns 401, as does a deleted or inactive account. The refresh token keeps its original lifetime. The JSON field `access` also contains the new access token, as required by the course contract. Responses use `Cache-Control: no-store`.

## API-06 – Password reset

**Request**

```json
{"email":"user@example.com"}
```

**200 response for any valid email, regardless of account existence**

```json
{"detail":"An email has been sent to reset your password."}
```

Only active accounts with usable passwords get a mail job. Invalid input returns 400 with `{"detail":"Invalid email address."}`. A disallowed origin returns 403. The endpoint gives the same 200 response for every valid address, including when a job cannot be queued. The response acknowledges the request without revealing the token or account details. Delivery is verified separately.

## API-07 – Password confirm

**Request**

```json
{"new_password":"newsecurepassword","confirm_password":"newsecurepassword"}
```

**200 response**

```json
{"detail":"Your Password has been successfully reset."}
```

Password confirmation requires the same allowed origin as login. The user ID and token must identify an active account with a usable password. The reset token is valid for one hour. The password fields must match, and the new password must pass Django's validators. An invalid link or invalid input returns 400 with `{"detail":"Invalid reset link or password."}`. A disallowed origin returns 403. A successful password change invalidates the link. The user remains unauthenticated and the response uses `Cache-Control: no-store`.

## API-08 – Video list

Send a GET request. The example 200 response lists the newest video first.

```json
[
  {"id":2,"created_at":"2023-01-02T12:00:00Z","title":"Another Movie","description":"Another Description","thumbnail_url":"http://127.0.0.1:8000/media/thumbnails/2.jpg","category":"Romance"},
  {"id":1,"created_at":"2023-01-01T12:00:00Z","title":"Movie Title","description":"Movie Description","thumbnail_url":"http://127.0.0.1:8000/media/thumbnails/1.jpg","category":"Drama"}
]
```

The course frontend expects an unpaginated JSON array. Return `[]` for an empty list. Include only ready videos, newest first. For equal timestamps, the higher ID comes first. The response includes the category name and builds the thumbnail URL using the request host. A missing or invalid access cookie returns 401. A database error while loading the catalogue returns 500 with a generic JSON message.

## API-09 – Playlist

Send a GET request. The 200 response uses `Content-Type: application/vnd.apple.mpegurl`. Each selected resolution has a media playlist, referred to as a master playlist in the course documentation.

```text
#EXTM3U
#EXT-X-VERSION:3
#EXT-X-TARGETDURATION:6
#EXT-X-MEDIA-SEQUENCE:0
#EXT-X-PLAYLIST-TYPE:VOD
#EXTINF:6.000,
000.ts/
#EXT-X-ENDLIST
```

The segment URI ends with a slash to match API-10. The playlist route ends with `index.m3u8`. Normalize the FFmpeg output in a controlled way when generating or serving it. Accept only the expected local segment references.

## API-10 – Segment

Send a GET request. The 200 response uses `Content-Type: video/MP2T` and contains binary MPEG-TS data. Missing videos or segments and unsupported resolutions return 404. Validate filenames strictly and derive the file path from approved values.

## Additional error cases proposed for approval

| Case | Proposed response |
| --- | --- |
| Invalid registration, password confirmation, or reset input | 400, JSON with a generic `detail` |
| Invalid login or inactive account | 401, uniform message |
| Unauthenticated playlist or segment request | 401 before file access |
| Disallowed origin | 403, JSON |
| Unexpected server error | 500, generic error |

Registration and password reset use errors that avoid disclosing extra account details. The contract still distinguishes a successful registration with 201 from a previously used email address. Full protection against account enumeration would require changing the contract. The example sort order from the course documentation was adjusted to match the checklist.
