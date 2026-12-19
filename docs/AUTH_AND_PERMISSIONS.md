# Authentication and permissions

The API uses email login and sends Simple JWT access and refresh tokens in HttpOnly cookies. Django Admin uses its own session and internal username.

[README](../README.md#project-documentation) · [API reference](API_REFERENCE.md) · [Email service](EMAIL_SERVICE.md)

## Table of Contents

- [Registration and activation](#registration-and-activation)
- [Cookies and permissions](#cookies-and-permissions)
- [Refresh, logout and password changes](#refresh-logout-and-password-changes)
- [Origin checks](#origin-checks)
- [Scope and verification](#scope-and-verification)

## Registration and activation

Registration creates an inactive account with a hashed password. The worker sends a signed link whose token is bound to the account and its email. The link can activate the account once within 24 hours. An inactive account cannot sign in. The course contract includes the demonstration activation token in the registration response. See the [security notes](development/security.md) for the consequence for mailbox ownership verification.

## Cookies and permissions

| Cookie | Lifetime | Used by |
| --- | --- | --- |
| `access_token` | 30 minutes | Video list, playlists and segments |
| `refresh_token` | 7 days | Refresh and logout |

Both cookies are host-only with `Path=/api/`, `HttpOnly` and `SameSite=Lax`. `AUTH_COOKIE_SECURE` controls the Secure attribute and defaults to `False` for the local HTTP setup. Protected video views read the access cookie and require an active account. All authenticated viewers can access ready videos. Django Admin controls video creation, retry and deletion through model permissions.

## Refresh, logout and password changes

Refresh validates the refresh token and current account state, then writes a new access cookie. The original refresh cookie keeps its expiry. The course response also carries the new access token in the JSON `access` field.

Logout blacklists the presented refresh token. It expires both cookies on the permitted origin even when the refresh token is missing or invalid. A previously issued access token keeps its regular lifetime after logout. A successful password change invalidates both previously issued token types for the account. The user signs in again with the new password. A reset link is valid for one hour and becomes invalid after the password change. See [cookie handling](../auth_app/api/cookies.py) and [refresh](../auth_app/services/refresh.py).

## Origin checks

Account POST routes require an exact `Origin` from `CORS_ALLOWED_ORIGINS`. With the course frontend this is normally `http://127.0.0.1:5500`. Missing, `null` and unlisted origins return `403`. CORS allows credentials for configured API origins. Django Admin uses its usual session and CSRF handling. See [the origin permission](../auth_app/api/permissions.py) and [local setup](../README.md#local-configuration).

## Scope and verification

The acceptance run checked HTTP cookie behavior with the separate frontend on `127.0.0.1`. The security notes record the course token response, local HTTP settings and the limits of the logout and rate-limit behavior. The account suite covers inactive accounts, expired tokens, incorrect origins and password-reset revocation. The browser demo checked loss of HLS access after logout. See [security evidence](development/security.md), [account tests](../auth_app/tests/) and [testing](TESTING.md).
