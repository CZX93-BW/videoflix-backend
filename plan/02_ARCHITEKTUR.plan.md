# Architektur

[Planungsübersicht](00_START.plan.md)

## Laufzeit

```mermaid
flowchart TD
  F[Frontend: 127.0.0.1:5500] --> N[Nginx: 8000]
  N --> B[Django / Gunicorn]
  N --> M[Öffentliche Thumbnails / static]
  B --> P[(PostgreSQL)]
  B --> R[(Redis: Cache und Queue)]
  R --> W[RQ Worker im Backend-Container]
  W --> P
  W --> V[FFmpeg und geschützter Speicher]
  W --> S[SMTP]
  B --> V
```

Nginx leitet API-Anfragen an Django weiter. Der Worker läuft im selben Container wie Gunicorn. Redis und PostgreSQL laufen als eigene Dienste. Das Frontend nutzt den unveränderten API-Basis-URL `http://127.0.0.1:8000/api/`.

## Anwendungsstruktur

```text
core/                      # Settings, URLs, WSGI, übergreifende Schutzlogik
auth_app/
    api/                   # URLs, Serializer, Views, Cookie-Authentifizierung
    services/              # Account-, Token- und E-Mail-Logik
    templates/auth_app/    # HTML- und Text-Mailvorlagen
    tests/
video_app/
    api/                   # URLs, Serializer, Views
    services/              # Upload, Storage, Konvertierung, Cache und Jobs
    tests/
protected_media/           # lokal, nicht versioniert
media/                     # öffentliche Thumbnails, nicht versioniert
plan/                      # Spezifikationen
docs/                      # Entwicklungs- und spätere technische Dokumentation
```

Die Models, Admin-Konfigurationen und Migrationen liegen in ihrer jeweiligen Django-App. Wiederverwendbare kleine Hilfsfunktionen liegen in thematisch passenden Modulen; kein generischer Sammelordner für fachfremde Logik. Der konkrete Modulzuschnitt darf sich mit den Tests ergeben.

## Request- und Job-Grenzen

- Serializer prüfen Eingaben. Services führen fachliche Änderungen aus; Views erzeugen Responses.
- Registrierung und Reset legen nötigen DB-Zustand an bzw. prüfen ihn; SMTP läuft nach dem Commit über RQ.
- Upload wird im Admin validiert, danach speichert das Backend die Quelle und stellt den Job in die Queue. Die HTTP-Anfrage konvertiert keine Videos.
- Der Worker verarbeitet ein Video und veröffentlicht es erst nach vollständiger Prüfung als Ready.
- Video-Liste prüft den JWT-Zugriff vor Cache-Lookup. Cache speichert gemeinsame Metadaten, keine Benutzerinformationen oder Tokens. Hostabhängige Thumbnail-URLs werden pro Response gebildet.
- Manifest und Segment werden nach Autorisierung aus geschütztem Storage gestreamt, nicht als JSON oder vollständiger In-Memory-Buffer.

## Unveränderbare Grenzen

Die bereitgestellte Nginx-Konfiguration stellt `/media/` ohne Authentifizierung bereit. Das geschützte Verzeichnis liegt außerhalb von MEDIA_ROOT, unter `/app/protected_media` auf dem vorhandenen Bind-Mount. Die Persistenz und Pfadrechte müssen im tatsächlichen Build geprüft werden. Der Entrypoint erfordert ein vorhandenes `username`-Feld. Die App-Namen müssen nicht den Beispielnamen in Dockerfile-Kommentaren entsprechen.
