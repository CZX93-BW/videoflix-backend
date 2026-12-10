# Testergebnisse

[Testplan](../../plan/09_TESTPLAN.plan.md)

## 07.12.2026 · Projektstart und P01a

| Prüfung | Ergebnis | Nachweis |
| --- | --- | --- |
| Lokaler Git-Stand | Arbeitsverzeichnis sauber | Übermittelte Ausgabe von git status -sb |
| GitHub-Verbindung | main verfolgt origin/main und ist synchronisiert | Übermittelte Ausgaben von git remote -v, git push -u origin main und git status -sb |
| P01a-Patch | Auf einer separaten Kopie mit der vorhandenen .gitignore anwendbar | git apply --check und anschließender Dateivergleich |
| Dokumentationsverweise | Relative Dateiverweise geprüft | Alle verlinkten Projektdateien sind im Paket enthalten |

P01a wurde lokal angewendet und versioniert. Das GitHub-Repository enthält den
Dokumentationsstand in Revision `941272a`.

## 07.12.2026 · P01b

| Prüfung | Ergebnis |
| --- | --- |
| Django-Tests | 19 bestanden. Geprüft sind unter anderem Kontoerstellung, Passwort-Hashing, Admin-Login und die Datenbankprüfung auf doppelte E-Mail-Adressen. |
| Zeilenabdeckung | 147 von 147 Anweisungen ausgeführt, 100 %. |
| Zweigabdeckung | 11 von 12 Zweigen ausgeführt, 91,7 %. Offen ist der Zweig, bei dem manage.py importiert statt direkt gestartet wird. |
| Kombinierte Coverage | 99,4 %. Generierte Migrationen und Testdateien sind von der Messung ausgenommen. |
| Migrationen | Initialmigration auf leerer PostgreSQL-Datenbank erfolgreich. makemigrations --check --dry-run meldet keine Abweichung. |
| Django-Systemcheck | Keine Fehler. |
| Staticfiles | collectstatic mit WhiteNoise erfolgreich. |
| Ruff | Lint und Formatprüfung bestanden. |
| Funktionslänge | Eigene Funktionskörper erfüllen die Grenze von 14 Zeilen. Docstrings und Tests sind ausgenommen. |

Die Komponententests liefen mit Python 3.12.16, Django 5.2.20 und Alpine 3.24.4
gegen eine separate PostgreSQL-19.0-Instanz. Die Testdatenbank wurde durch Django
angelegt und nach dem Testlauf entfernt. Die Datenbankzugriffe waren echt.

P01b wurde lokal übernommen und in Revision `0ca39a6` auf GitHub übertragen.
Die lokale Ausführung unter Windows ist im Abschnitt zu P01c dokumentiert.

## 07.–08.12.2026 · P01c

| Prüfung | Ergebnis |
| --- | --- |
| Kursdateien | Die Inhalte aller sieben Dateien stimmen byteweise mit der Revision d7d4850 überein. Das Entrypoint-Skript hat lokal das Ausführungsrecht. |
| Shell-Syntax | sh -n backend.entrypoint.sh erfolgreich. |
| Patch-Anwendung | Auf Revision 0ca39a6 mit LF- und CRLF-Arbeitskopie geprüft. core.autocrlf=input beim Anwenden erhält LF im Entrypoint. |
| Compose-Konfiguration | docker compose config --quiet mit einer lokalen Testkonfiguration erfolgreich. |
| Entrypoint auf Alpine | Staticfiles und Migrationen erfolgreich. Der erste Start legt den Superuser an, der zweite erkennt den vorhandenen Account. |
| Gunicorn und Nginx | Admin-Login per HTTP mit CSRF erfolgreich. Admin-CSS und eine öffentliche Testdatei sind erreichbar. Direkte Aufrufe einer privaten Testdatei und der .env liefern 404. |
| Redis-Cache | Wert in DB 1 gespeichert und gelesen. Die TTL beträgt 900 Sekunden. |
| RQ-Worker | Der vom Entrypoint gestartete Worker verarbeitet einen Testjob aus DB 0 und liefert das erwartete Ergebnis. |

Die Komponententests vom 07.12.2026 nutzten Alpine 3.24.4 mit Python 3.12.16,
PostgreSQL 19.0, Redis 8.12.1 und Nginx 1.31.10. Nginx lief als eigener Prozess
mit den Routingregeln der Vorlage, lokalen Testpfaden und einem Testport.
Die Vorlage im Projekt enthält die ursprünglichen Pfade und Dienstenamen.

## 08.12.2026 · P01c, lokaler Docker-Test unter Windows

Nachweis sind die übermittelten CMD-Ausgaben und die bestätigten Browser-Logins.
Die Umgebung ist Windows 10.0.26300.10075 mit Docker Desktop und dem Kontext
desktop-linux. Der Docker-Client meldet Version 29.9.3. Die Backend-Logs zeigen
Gunicorn 27.0.1 und RQ 3.0.1. Die oben genannten Versionen der Komponentenprüfung
sind kein Nachweis für die lokal gezogenen Images.

| Prüfung | Ergebnis |
| --- | --- |
| Compose-Konfiguration | config --quiet ohne Fehler. |
| Docker-Build und Start | up --build -d erfolgreich. Alle vier Dienste laufen, PostgreSQL meldet healthy. |
| Erster Entrypoint-Start | Initialmigrationen erfolgreich, 155 Staticfiles kopiert und Admin-Account angelegt. |
| Admin-Login | Anmeldung im Browser unter 127.0.0.1:8000/admin/ bestätigt. |
| Django-Systemcheck | Keine Fehler. |
| Migrationsprüfung | makemigrations --check --dry-run meldet No changes detected. |
| Django-Tests | 19 Tests in 1,804 Sekunden bestanden. Separate PostgreSQL-Testdatenbank angelegt und entfernt. |
| Zeilenabdeckung | 147 von 147 Anweisungen ausgeführt, 100 %. |
| Zweigabdeckung | 11 von 12 Zweigen ausgeführt, 91,7 %. Nicht ausgeführt ist manage.py, 16->exit beim Import des Moduls. |
| Kombinierte Coverage | 99 % in der Konsolenausgabe. |
| Ruff | Lint bestanden, 38 Dateien bereits korrekt formatiert. |
| Container neu erstellen | down ohne Volume-Löschung und up -d erfolgreich. Alle vier Dienste laufen erneut. |
| Datenbank-Persistenz | Keine Migrationen mehr offen. Entrypoint erkennt den bestehenden Admin-Account; erneuter Login mit denselben Zugangsdaten bestätigt. |
| Staticfiles nach Neustart | 155 Dateien unverändert vorhanden. |
| Gunicorn und RQ nach Neustart | Gunicorn gestartet, RQ-Worker lauscht erneut auf default. |

P01 ist lokal geprüft. Der echte RQ-Testjob und die Cache-Prüfung gehören zum
separaten Komponententest. Der Windows-Test bestätigt den Workerstart, aber noch
keinen fachlichen Mail- oder Videojob. Medienpersistenz wird mit P05/P06 geprüft.
Die genauen lokalen Image-Versionen werden zur Abnahme erfasst. Ein vollständiger
Compose-Test auf einem Linux- oder macOS-Host wurde nicht durchgeführt.

## 10.12.2026 · P02a, Kontoaktivierung

Die Tests liefen mit Python 3.12.16 auf Alpine und einer separaten
PostgreSQL-19.0-Instanz. Ausgangspunkt ist der geprüfte GitHub-Stand 515d8ac.

| Prüfung | Ergebnis |
| --- | --- |
| TDD-Rotphase | Nach Ergänzung des Tokengenerators scheitern die neuen API-Fälle mit 404 am noch fehlenden Endpunkt. |
| Django-Tests | 31 Tests in 2,598 Sekunden bestanden, davon zwölf neue Aktivierungstests. |
| Aktivierungsvertrag | Gültiger Link liefert 200 mit der dokumentierten Meldung; Account wird aktiv. Passwort und Admin-Berechtigungen bleiben unverändert, keine Login-Cookies. |
| Fehlerfälle | Ungültige oder unbekannte UID, manipulierter Token, falscher Zweck, fremder Account und geänderte E-Mail liefern dieselbe allgemeine 400-Antwort. |
| Gültigkeit | Bei 24 Stunden gültig, danach abgelaufen. Unabhängigkeit von PASSWORD_RESET_TIMEOUT geprüft. |
| Einmaligkeit | Wiederholung und bereits aktiver Account werden abgelehnt. |
| Parallele Requests | Zwei unabhängige Datenbankverbindungen liefern einmal 200 und einmal 400. |
| HTTP-Verhalten | HEAD und POST liefern 405 ohne Aktivierung. OPTIONS liefert 200 ohne Aktivierung. Erfolgs- und Fehlerantworten enthalten no-store. |
| Zeilenabdeckung | 198 von 198 Anweisungen ausgeführt, 100 %. |
| Zweigabdeckung | 13 von 14 Zweigen ausgeführt, 92,9 %. Offen bleibt manage.py, 16->exit. |
| Kombinierte Coverage | 99,5 %, in der Konsolenausgabe als 99 % dargestellt. |
| Systemcheck und Migrationen | Keine Fehler, keine Modelländerungen erkannt. |
| Ruff und Funktionslänge | Lint bestanden, 45 Dateien formatiert. Eigene Funktionskörper halten die Grenze von 14 Zeilen ein. |

### Lokaler Nachweis unter Windows

Der Patch wurde lokal angewendet. Die übermittelten CMD-Ausgaben bestätigen
31 bestandene Tests in 2,424 Sekunden unter Windows 10.0.26300.10248 mit
Docker Desktop. Die PostgreSQL-Testdatenbank wurde angelegt und entfernt.
198 von 198 Anweisungen sind abgedeckt, ebenso 13 von 14 Zweigen. Die kombinierte
Coverage wird als 99 % angezeigt. Der Systemcheck ist fehlerfrei, die
Migrationsprüfung erkennt keine Änderungen. Ruff meldet keine Befunde und
45 bereits formatierte Dateien.

P02a ist lokal geprüft. Registrierung, Mailversand und der Browser-Flow mit dem
Kursfrontend gehören zu den folgenden Teilpaketen. P02 ist noch nicht abgeschlossen.
