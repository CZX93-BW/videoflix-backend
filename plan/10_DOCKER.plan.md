# Docker setup

[Planning overview](00_START.plan.md)

The files `backend.Dockerfile`, `backend.entrypoint.sh`, `docker-compose.yml`, `nginx.conf`, `.dockerignore`, and `.gitattributes` were copied byte-for-byte from revision `d7d4850fad03c9ad09eacb845f4dd2e4acacc9fa`. The entrypoint is executable in the local checkout. [Course Docker material](https://github.com/Developer-Akademie-Backendkurs/material.videoflix-docker-files/tree/d7d4850fad03c9ad09eacb845f4dd2e4acacc9fa)

## Services

| Service | Responsibility |
| --- | --- |
| db | PostgreSQL, health check, and `postgres_data` volume |
| redis | Redis and `redis_data` volume |
| backend | Python 3.12 on Alpine, FFmpeg, Gunicorn, and RQ worker |
| web | Nginx on host port 8000, static files and public media |

The backend bind-mounts the checkout at `/app` and uses separate media and static volumes. Nginx can read the public volumes and project directory. Its supplied configuration directly serves only `/static/` and `/media/`. Private video output sits outside those directories. The entrypoint runs `collectstatic`, `makemigrations`, and `migrate` and creates the superuser. It starts `rqworker default` and Gunicorn. Keep LF line endings in the shell script.

## Settings and dependencies

The Django project is `core`. It uses PostgreSQL, `django_rq`, `django-redis`, WhiteNoise, Gunicorn, `psycopg2-binary`, `python-dotenv`, DRF, SimpleJWT, and CORS support. Package versions are pinned in `requirements.txt` and checked with Python 3.12 on Alpine. The course guide still references `STATICFILES_STORAGE`. The Django 5.2 project uses `STORAGES` for static files and ran `collectstatic` successfully. Private file storage is configured separately from `MEDIA_ROOT`.

Use `.env.example` to create the local `.env`. It keeps the original course variable names and leaves the required secrets blank. Set a new secret and separate local database and Admin passwords in `.env`, and parse `DEBUG` as a boolean. Extra settings cover the frontend URL, allowed origins, and email backend. Redis DB 0 is for jobs and DB 1 is for the cache. Generate local credentials before starting the application.

## Startup and verification

**Windows CMD**

```cmd
if not exist .env copy .env.example .env
```

**Linux and macOS**

```sh
test -f .env || cp .env.example .env
chmod +x backend.entrypoint.sh
```

Create `.env` only if it is missing. Set the values locally and start Docker Desktop or Docker Engine with Compose.

```sh
docker compose config --quiet
docker compose up --build -d
docker compose ps
docker compose exec backend python --version
docker compose exec backend ffmpeg -version
docker compose exec backend ffprobe -version
```

Before the first regular `docker compose up`, define the custom user model and `AUTH_USER_MODEL` and include the initial migration. This lets the entrypoint create the correct schema and avoids switching models after startup.

The [test log](../docs/development/test_results.md) records the component checks and the Windows Docker build, startup, Admin login, and container recreation. Running `down` while retaining the volumes and then `up` preserves the Admin account. Gunicorn and RQ start again. The initial local suite passed 19 tests. The system check, migration check, and Ruff also passed.

PostgreSQL, Redis, and Nginx use `latest`, and the Python base tag can change. Record the resolved versions at acceptance and keep the supplied image tag policy. The local build confirmed installation of the Alpine dependencies. A local `.venv` and later media persistence remain review points. The course ignore file does not list `.venv` explicitly, so prefer a virtual environment outside the Docker build context if one is needed.

The supplied `COPY . .` can copy private media and local artifacts into image layers. The Docker build context is independent of `.gitignore`. Check the context before every rebuild. If it contains private files, pause until the build can use a clean context with the original course files. Publish images only when they are free of test and private media.
