# Docker-Setup

[Planungsübersicht](00_START.plan.md)

Die Dateien `backend.Dockerfile`, `backend.entrypoint.sh`, `docker-compose.yml`, `nginx.conf`, `.dockerignore`, `.gitattributes` und `.env.template` wurden bytegleich aus Revision `d7d4850fad03c9ad09eacb845f4dd2e4acacc9fa` übernommen. Das Entrypoint-Skript hat lokal das Ausführungsrecht. [DA Docker-Material](https://github.com/Developer-Akademie-Backendkurs/material.videoflix-docker-files/tree/d7d4850fad03c9ad09eacb845f4dd2e4acacc9fa).

## Dienste

| Dienst | Aufgabe |
| --- | --- |
| db | PostgreSQL, Healthcheck, Volume postgres_data |
| redis | Redis, Volume redis_data |
| backend | Python 3.12 Alpine, FFmpeg, Gunicorn, RQ Worker |
| web | Nginx, Host-Port 8000, statische und öffentliche Mediendateien |

Backend bind-mountet das Projekt nach `/app`, plus eigene Media- und Static-Volumes. Nginx sieht die öffentlichen Volumes read-only und das Projektverzeichnis, liefert aber laut vorhandener Konfiguration nur `/static/` und `/media/` direkt aus. Private Videoausgaben liegen außerhalb dieser Verzeichnisse. Entrypoint führt collectstatic, makemigrations, migrate und Superuser-Erstellung durch, startet `rqworker default` und Gunicorn. Shell-Script muss LF behalten.

## Einstellungen und Abhängigkeiten

Projektname `core`, PostgreSQL-Engine, `django_rq`, `django-redis`, WhiteNoise, Gunicorn, `psycopg2-binary`, `python-dotenv`, DRF, SimpleJWT und CORS-Support. Die Python-Paketversionen sind in requirements.txt festgeschrieben und mit Python 3.12 auf Alpine geprüft. Django 5.2 verwendet `STORAGES` für Staticfiles; die DA-Anleitung nennt noch `STATICFILES_STORAGE`. STORAGES ist eingerichtet und collectstatic wurde erfolgreich ausgeführt. Private FileStorage ist getrennt von MEDIA_ROOT konfiguriert.

Alle DA-Variablennamen beibehalten. `.env.example` mit sinnvollen Platzhaltern ohne echte Passwörter; `.env.template` original belassen. Lokale `.env` mit neuem Secret und eigenen DB-/Admin-Passwörtern. `DEBUG` korrekt als booleschen Wert einlesen. Ergänzende Variablen für Frontend-URL, erlaubte Origins und E-Mail-Backend. Redis-DB 0 für Jobs, DB 1 für Cache. Keine Secrets aus Beispielwerten in Laufzeit übernehmen.

## Start und Prüfung

Windows CMD
```cmd
if not exist .env copy .env.example .env
```
Linux/macOS
```sh
test -f .env || cp .env.example .env
chmod +x backend.entrypoint.sh
```
Nur ausführen, wenn `.env` noch nicht vorhanden ist. Danach Werte lokal setzen; Docker Desktop bzw. Docker Engine mit Compose starten.
```sh
docker compose config --quiet
docker compose up --build -d
docker compose ps
docker compose exec backend python --version
docker compose exec backend ffmpeg -version
docker compose exec backend ffprobe -version
```

Vor dem ersten regulären `docker compose up` müssen das Custom User Model, AUTH_USER_MODEL und die initiale Migration vorhanden sein. Andernfalls legt der Entrypoint das Standardmodell an und erschwert einen späteren Modellwechsel.

Die Komponentenprüfungen sowie Docker-Build, Start, Admin-Login und Neuerstellen der Container unter Windows sind im [Testprotokoll](../docs/development/test_results.md) dokumentiert. Nach down ohne Volume-Löschung und up bleibt der Admin-Account erhalten. Gunicorn und RQ starten erneut. Die lokale Testausführung umfasst 19 bestandene Tests; Systemcheck, Migrationsprüfung und Ruff sind ebenfalls bestanden. PostgreSQL-, Redis-, Nginx-Image-Tags `latest` und Python-Basistag sind nicht vollständig reproduzierbar. Tatsächlich gezogene Versionen bei Abnahme notieren. Keine Änderung der Vorgaben zum Tag-Pinning. Die Installation der Alpine-Abhängigkeiten ist durch den lokalen Build bestätigt. `.venv` im Build-Kontext (DA-ignore-Datei berücksichtigt sie nicht explizit) und die spätere Medienpersistenz bleiben Prüfpunkte. Lokale `.venv` daher vorzugsweise außerhalb des Docker-Build-Kontexts anlegen, sofern benötigt. Der unveränderte Dockerfile-Befehl `COPY . .` kann private Videodateien und lokale Artefakte in Image-Layer übernehmen. `.gitignore` schützt davor nicht. Vor jedem Rebuild den Build-Kontext auf private Daten prüfen; bei vorhandenen privaten Dateien den Build unterbrechen, bis eine sichere Vorgehensweise ohne Änderungen an DA-Dateien festgelegt ist. Keine Images mit Test- oder privaten Medien veröffentlichen.
