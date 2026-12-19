# Account email delivery

Django builds HTML and plain-text messages for activation and password reset. The RQ worker delivers them using the configured Django email backend.

[README](../README.md#project-documentation) · [Authentication](AUTH_AND_PERMISSIONS.md) · [Background tasks](BACKGROUND_TASKS.md)

## Table of Contents

- [Message flows](#message-flows)
- [Local and SMTP configuration](#local-and-smtp-configuration)
- [Delivery failures](#delivery-failures)
- [Activation recovery](#activation-recovery)
- [Verification](#verification)

## Message flows

| Message | When it is queued | Link opened by the recipient |
| --- | --- | --- |
| Activation | After the inactive account is saved | `FRONTEND_BASE_URL/pages/auth/activate.html?uid=…&token=…` |
| Password reset | After a reset request for an active account with a usable password | `FRONTEND_BASE_URL/pages/auth/confirm_password.html?uid=…&token=…` |

The frontend passes the link parameters to the API. Before each delivery attempt, the worker checks that the account is still eligible and the queued token is still valid. Each email has HTML and plain-text content with the same link. The HTML embeds the Videoflix logo from the course assets. See the [rendering and queue code](../auth_app/services/emails.py), [templates](../auth_app/templates/auth_app/emails/) and [course asset attribution](../auth_app/assets/README.md).

## Local and SMTP configuration

The default console backend writes messages to the backend logs. It is sufficient for the local demo. The automated test settings use Django's in-memory backend. Keep activation and reset links private in either mode.

| Setting | IONOS configuration used in the verification run |
| --- | --- |
| `EMAIL_BACKEND` | `django.core.mail.backends.smtp.EmailBackend` |
| `EMAIL_HOST` | `smtp.ionos.de` |
| `EMAIL_PORT` | `587` |
| `EMAIL_USE_TLS` | `True` |
| `EMAIL_USE_SSL` | `False` |
| `EMAIL_HOST_USER` and `DEFAULT_FROM_EMAIL` | The full mailbox address used for the test |
| `EMAIL_HOST_PASSWORD` | The mailbox password saved locally in `.env` |
| `FRONTEND_BASE_URL` | `http://127.0.0.1:5500` for the supplied local frontend |

Apply changes to the backend and its worker by recreating the backend container:

```sh
docker compose up -d --no-deps --force-recreate backend
```

## Delivery failures

SMTP connections have a 20-second timeout. The worker allows up to three immediate retries for temporary SMTP errors and interrupted connections. Permanent failures go to the RQ failed-job registry. A retry can deliver a duplicate if the server accepted the message before the connection failed.

If Redis is unavailable during a reset request, the API keeps its generic acknowledgement and the backend logs the queue error. When Redis recovers, request the reset again. See [mail jobs](../auth_app/tasks.py) and [operational issues](ISSUES_AND_SOLUTIONS.md).

## Activation recovery

If registration returns `503` after saving the inactive account, check the backend log for the account ID and check the queue before enqueueing another delivery. After Redis recovers, open `docker compose exec backend python manage.py shell` and substitute the affected inactive account ID for `42`:

```python
from auth_app.models import User
from auth_app.services.emails import enqueue_activation_email
from auth_app.tokens import make_activation_token

account = User.objects.get(pk=42, is_active=False)
enqueue_activation_email(account.pk, make_activation_token(account))
```

## Verification

P04c recorded delivery through an IONOS mailbox from the Windows Docker setup. P08b used a local STARTTLS receiver and a real worker to verify both templates and complete both link flows through the course frontend. See the [test evidence](development/test_results.md) and [email plan](../plan/06_EMAIL.plan.md).
