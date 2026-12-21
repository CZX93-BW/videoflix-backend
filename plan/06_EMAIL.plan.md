# Email delivery

[Planning overview](00_START.plan.md)

## Delivery and configuration

Use Django's email framework for multipart HTML and plain-text messages. Write activation and reset messages in English using the course designs. The frontend includes two PNG design mockups and an SVG logo under `EmailTemplates_Backend/`. The project supplies its own HTML. Verify rendering and asset rights before use, and keep real credentials local.

| Environment | Backend |
| --- | --- |
| Automated tests | Django in-memory backend |
| Local acceptance without a mailbox | Console |
| Real delivery | IONOS SMTP |

```dotenv
EMAIL_HOST=smtp.ionos.de
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
DEFAULT_FROM_EMAIL=
FRONTEND_BASE_URL=http://127.0.0.1:5500
```

Keep the environment variable names supplied by the course. Add `EMAIL_BACKEND` for test and acceptance environments. Confirm the IONOS address, credentials, and SMTP connectivity when configuring delivery. Console output contains message contents and is for local use.

## Workflow

1. Validate the account or reset request.
2. Enqueue a job in `default` after the database commit. A mail delivery failure must leave the existing account available for recovery.
3. Build the frontend URL with properly encoded parameters and render both message parts in the job.
4. Send through the configured Django backend and limit retries for temporary failures.

Activation link: `/pages/auth/activate.html?uid=<uidb64>&token=<token>`.

Reset link: `/pages/auth/confirm_password.html?uid=<uidb64>&token=<token>`.

The activation token returned by the API must match the token sent by email. A delayed reset job should skip stale links and links that have since become invalid. The job receives the account ID and the original token. RQ and Redis are available internally. A 200 or 201 response acknowledges the request. Verify SMTP delivery separately.

## Study and test points

- Study the SMTP backend, `EmailMultiAlternatives`, configuration, and error handling. [Django Sending Email](https://docs.djangoproject.com/en/5.2/topics/email/)
- Check the queue and enqueueing after commit. [Django RQ](https://github.com/rq/django-rq)
- Verify SMTP connection details during setup. [IONOS server settings](https://www.ionos.de/hilfe/e-mail/allgemeine-themen/serverinformationen-fuer-imap-pop3-und-smtp/)

Test the recipient, subject, HTML and text, link, expiry, generic responses, requests for missing accounts, and delivery errors. Send a real test message to a test mailbox and check desktop and narrow layouts, including the complete link flow. Keep notes in [the documentation study log](../docs/development/documentation_study.md).

## Implementation in P02b

The activation design was reviewed visually. The email contains HTML, plain text, and the course logo as a PNG embedded by Content-ID. The source, conversion, and license are documented in [the asset README](../auth_app/assets/README.md). With no first name, the greeting is “Dear Videoflix user”. SMTP connections time out after 20 seconds.

The job receives the account ID and original token. It skips missing, active, or changed accounts and invalid or expired tokens. The generic job title omits email addresses and tokens. SMTP 4xx responses and connection failures can trigger up to three immediate retries. Permanent SMTP errors are reported without the confidential server response. If the server accepts mail before the acknowledgement is interrupted, a retry can deliver a duplicate. At this stage, mail-client rendering and the IONOS check remain open. P02c connects registration to the job.

## Implementation in P04b

The reset message reuses the text and HTML rendering and embedded logo from the shared email code. The button and logo placement follow the course design. The text states a one-hour lifetime, matching the actual token setting. The worker checks the token again and skips expired or invalidated links. The link opens the course frontend's password confirmation page. P04c covers IONOS delivery and mail-client rendering.

## Verification in P04c

Activation and password reset were first checked in the course frontend with the console backend. The test email then reached the IONOS mailbox through `smtp.ionos.de:587` with STARTTLS. Activation and login also worked using the IONOS test account. Login after reset was confirmed. Comparing the rendering on narrow devices remained open at this stage. See the [test log](../docs/development/test_results.md).
