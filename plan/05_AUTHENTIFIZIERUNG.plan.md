# Authentication and security

[Planning overview](00_START.plan.md)

## JWT and cookies

Use DRF SimpleJWT with its blacklist app. Protected API endpoints authenticate with `access_token` from the HttpOnly cookie. Use `refresh_token` only for logout and refresh. Access lasts 30 minutes and refresh lasts seven days. The frontend renews the access token every 20 minutes. Cookie authentication is the supported path for protected endpoints.

The proposed cookie settings are host-only scope, `Path=/api/`, `SameSite=Lax`, and `HttpOnly`. Enable `Secure` under HTTPS and leave it off for local HTTP. Match cookie expiry to each JWT. Use the same path and domain when clearing the cookie. Use `127.0.0.1` for both applications, with separate ports. Django Admin keeps a separate session.

Logout revokes the current refresh token and clears both cookies. Previously issued access tokens expire on their normal schedule. When the password changes, SimpleJWT rejects both types of tokens for that account immediately. Enabling this setting requires users with earlier tokens to log in again.

## Account activation and password reset

Use separate token purposes. The activation link lasts 24 hours and the reset link lasts one hour. The UID is Base64-encoded and public. Activation must check that the account is inactive. A password change must invalidate the reset link. The proposed approach uses Django's token mechanisms with separate salts and expiry limits. Use transactions to enforce single use under concurrent requests. Django validates passwords with a minimum length of eight and stores their hashes. The course contract returns the activation token in the registration response, which limits mailbox ownership verification. This limitation is documented for the submission.

## CSRF and CORS

The frontend sends credentialed requests without a CSRF header. The plan calls for a server-side check of the exact configured origin on state-changing API requests, including login, registration, refresh, logout, and reset. Reject missing, untrusted, or `null` origins. An equivalent Referer fallback remained open at the planning stage. Allow credentialed CORS only for explicit frontend origins. Origin validation handles the request protection that CORS alone does not provide. Handle OPTIONS preflights separately and retain Django Admin's standard CSRF protection.

The required activation GET changes account state. A single-use, purpose-bound token is its main protection. Test any additional activation origin check against the email-link flow. Postman requests follow the same origin rules.

## Additional protections

- Use generic authentication errors and the same reset response for known and unknown addresses. Check timing differences.
- Follow the course contract, which specifies no rate limits. Document the risks of repeated credential attempts and mail spam, and record any API deviations.
- Keep passwords, tokens, SMTP credentials, and private email content out of logs.
- Keep protected media outside Nginx's public `/media/` path. Validate paths and allowed resolutions.
- Prevent shared HTTP caches from storing private streaming responses.
- Generate `SECRET_KEY` and credentials locally. Keep examples free of real keys.

See [Django Auth](https://docs.djangoproject.com/en/5.2/topics/auth/default/), [Django Settings](https://docs.djangoproject.com/en/5.2/ref/settings/), and [SimpleJWT](https://django-rest-framework-simplejwt.readthedocs.io/en/stable/).

## Implementation in P02c

The DRF permission `TrustedOrigin` uses `CORS_ALLOWED_ORIGINS` as the exact origin allowlist. It rejects missing and `null` origins and uses the `Origin` header directly. It first protects the registration POST. P03 and P04 reuse the same permission.

## Login in P03a

Lookup through `Lower(email)` matches the database uniqueness rule. Login accepts an active account with a valid password. Django verifies the password hash. For an unknown address, the code still computes a password hash. Django Admin continues to use the internal username.

SimpleJWT issues a token pair after successful authentication. Both cookies are host-only, HttpOnly, and `SameSite=Lax`, with path `/api/`. Each cookie uses its token's lifetime. `AUTH_COOKIE_SECURE` is off by default for local HTTP and is enabled for HTTPS. Later packages add refresh, logout, and access-cookie authentication.

## Refresh and access cookie in P03b

On refresh, SimpleJWT checks the signature, token type, expiry, blacklist, and current account status. The POST uses the same origin check as login. A valid refresh cookie can renew access after the access token expires. The existing refresh cookie retains its seven-day lifetime.

DRF's default authentication reads the access cookie. The authenticator delegates token and account validation to SimpleJWT. Public endpoints continue to declare their own permissions. The test URL configuration defines a private route that exercises the default authentication planned for video endpoints.

## Logout in P03c

Logout uses the existing origin protection. SimpleJWT revokes the valid token from the refresh cookie. Both cookies expire with `Max-Age=0` and the same path and attributes used at login. The endpoint also expires them when the refresh token is missing or invalid. Other refresh tokens for the same account remain valid. Previously issued access tokens expire on their regular schedule.

## Password confirmation in P04a

Django's generator uses a separate salt for API reset links and `PASSWORD_RESET_TIMEOUT=3600`. The token depends on the password hash and email address, among other fields. A transaction with a row lock keeps token validation, password validation, and saving together. Only one password change can succeed when requests arrive concurrently. Activation and password confirmation share the user ID lookup and use distinct tokens and lifetimes. Since P08b, SimpleJWT also checks whether the password has changed when authenticating protected and refresh requests.

## Reset request in P04b

The reset request validates input and origin. Login and reset use the same email lookup. The endpoint gives the same 200 response to every valid email address. The queue receives the token generated when the eligible account requested a reset. The security notes retain the known timing differences for review.
