# Testplan

[Planungsübersicht](00_START.plan.md)

TDD nach Red-Green-Refactor. Kleine Tests für Verhalten, dann Umsetzung. Django TestCase / DRF APITestCase; echte PostgreSQL-Testdatenbank im Container. Redis-Testnamespace bzw. getrennte Testdatenbank; kein Löschen produktiver oder lokaler Entwicklungsdaten. SMTP LocMem, FFmpeg/Subprocess und Queue an den äußeren Grenzen mocken. Tests mit echter Konvertierung und tatsächlichem RQ-Worker getrennt ausführen.

## Testmatrix

| ID | Umfang | Erwartung |
| --- | --- | --- |
| AT-01 | Registrierung, E-Mail-Validierung, Duplikat auch in anderer Schreibweise, Bestätigung, Hash, inaktiv | 201 und dokumentierter Body; Fehler allgemein |
| AT-02 | Aktivierung gültig, abgelaufen, falscher Zweck, UID ungültig, Wiederverwendung und parallele Aktivierung | 200 einmalig; sonst 400 |
| AT-03 | Login aktiv, falsch, unbekannt, inaktiv | Korrekte Cookies bzw. einheitlicher Fehler |
| AT-04 | Logout ohne, mit gültigem, manipuliertem und gesperrtem Refresh | Vertragsstatus; Cookies gelöscht, Refresh nicht erneuerbar |
| AT-05 | Refresh ohne, abgelaufen, manipuliert, gesperrt, gültig | 400/401/200; nur neuer Access-Cookie |
| AT-06 | Reset bekannte/unbekannte E-Mail, ungültige Eingabe | Gleicher öffentlicher Erfolg für gültige Adressen; Mail nur bei zulässigem Account |
| AT-07 | Reset gültig, abgelaufen, Wiederverwendung, Passwortfehler | Passwortwechsel nur mit gültigem Link; altes Passwort nicht verwendbar |
| AT-08 | JWT fehlend, abgelaufen, falscher Typ; alle Video-GETs | Kein Zugriff ohne gültiges Access-Token |
| AT-09 | Liste leer, mehrere Genres, Ready-Filter, Sortierung, Thumbnail-URLs | Exakte JSON-Struktur, keine unverarbeiteten Videos |
| AT-10 | Playlist und Segment je Auflösung; fehlt, ungültige Auflösung, falscher Dateiname, Traversal | Richtiger MIME-Type und Inhalt; sonst 404 bzw. 401 |
| AT-11 | Direkte Nginx-Media-URLs, private Pfade, Symlinks | Kein unautorisierter Zugriff auf Videoquelle oder HLS |
| AT-12 | Origin erlaubte/fremde/fehlende/null, Preflight, Cookie-Flags, Admin-CSRF | Keine unerlaubte Zustandsänderung; unverändertes Frontend funktioniert |
| AT-13 | Upload gültig, falsche Endung, falscher Container, zu kleine Auflösung, fehlender Videostream | Validierung vor Veröffentlichung |
| AT-14 | Job nach Commit, Rollback, Doppeljob, Retry, Timeout, dauerhafter Fehler, Lösch-Race | Konsistenter Status und keine unvollständige Ausgabe |
| AT-15 | Cache-Hit, Miss, TTL, Änderung, Löschung, Kategorie, Verarbeitung, Race | Keine veralteten Daten nach Invalidierung |
| AT-16 | Mail HTML/Text, Empfänger, Link, Versandfehler | Vorlage korrekt, Geheimnisse nicht in Fehlerlogs |
| AT-17 | Reale FFmpeg-Ausgabe, HLS.js, Qualität, Seek, Vollbild | 480p/720p/1080p spielbar; keine ungeschützten Dateien |
| AT-18 | Realer SMTP-Versand und Link-Flows | E-Mail kommt an und wird korrekt dargestellt |
| AT-19 | Docker Clean Start, Neustart, Migrationen, Admin, Volumes | Start ohne Änderungen an DA-Dateien; persistente Daten |

## Messung und Werkzeuge

Coverage.py mit `branch = True`. Mindestens 95 % Zeilenabdeckung, Ziel 100 %; Branch Coverage separat ausweisen. Vorschlag: auch kombinierte Coverage mindestens 95 %. Generierte Migrationen und Testcode dürfen nachvollziehbar von der eigenen Produktionscode-Messung getrennt werden; keine pauschalen Ausschlüsse von fachlichen Fehlerpfaden. Keine Abdeckung vortäuschen. Die Testkonfiguration muss die Trennung von echter und gemockter Integration dokumentieren.

Vorgesehene Befehle nach Einrichtung:
```sh
docker compose exec backend python manage.py check
docker compose exec backend python -m coverage run --branch manage.py test
docker compose exec backend python -m coverage report --fail-under=95
docker compose exec backend python manage.py makemigrations --check --dry-run
docker compose exec backend python -m ruff check .
docker compose exec backend python -m ruff format --check .
```

Die genaue Ausführung der separaten Integrationssuite wird nach Einrichtung ergänzt. Postman prüft die tatsächlichen API-Responses, der Browser den unveränderten Frontend-Flow. Testergebnisse und Laufzeitumgebung werden erst nach Ausführung eingetragen. Docker-Tests auf Windows, zusätzliche Linux/macOS-Anleitung ohne Behauptung nicht durchgeführter Tests.
