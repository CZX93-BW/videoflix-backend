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

## 11.12.2026 · P02b, Aktivierungsmail

Ausgangspunkt ist GitHub-Revision 7e9f573, anhand der Blob-Hashes mit der
Arbeitskopie abgeglichen. Der Komponentenlauf verwendet Python 3.12.16 auf Alpine,
Django 5.2.20, PostgreSQL 19.0, Redis 8.12.1 und RQ 3.0.1. Dies ist kein lokaler
Windows-Docker-Nachweis und kein vollständiger Compose-Test auf Linux/macOS.

| Prüfung | Ergebnis |
| --- | --- |
| TDD-Rotphase | Die neue Testdatei scheitert zunächst am fehlenden Mailmodul. Die bestehenden 31 Tests bestehen weiterhin. |
| Django-Tests | 48 Tests in 10,711 Sekunden bestanden; 17 neue Mail-/Queue-Fälle. |
| Mailinhalt | Empfänger, konfigurierter Absender, Betreff, Text/HTML, maskierte Anrede und eingebettetes PNG geprüft. |
| Link | Frontend-Pfad, kodierte UID und unveränderter Token in Text und HTML geprüft. |
| Veraltete Jobs | Kein Versand für gelöschten oder aktiven Account, geänderte E-Mail sowie ungültigen oder abgelaufenen Token. |
| Commit und Rollback | Job erst nach Commit; Rollback verwirft den Callback. Enqueue-Fehler bleibt sichtbar. |
| Echter Worker | Forkender RQ-Worker verarbeitet Redis-Job erfolgreich; LocMem meldet eine versendete Nachricht. Bereits aktivierter Account wird übersprungen. |
| Temporäre Fehler | Simulierter SMTP-450-Fehler endet nach drei Retries im Failed-Status; keine weitere Nachricht in der Queue. |
| Permanente Fehler | Simulierter SMTP-550-Fehler endet ohne Retry in Failed. Fehlertext enthält weder private SMTP-Antwort noch Token. |
| Zeilenabdeckung | 257 von 257 Anweisungen ausgeführt, 100 %. |
| Zweigabdeckung | 25 von 26 Zweigen ausgeführt, 96,2 %. Offen bleibt manage.py, 16->exit. |
| Kombinierte Coverage | 99,6 %, in der Konsolenausgabe als 99 % dargestellt. |
| Systemcheck, Migrationen und Staticfiles | Keine Fehler; Migrationen erfolgreich und keine neuen Modelländerungen erkannt. |
| Ruff und Funktionslänge | Lint und Formatprüfung bestanden; eigene Funktionskörper höchstens 14 Zeilen, Tests und Docstrings ausgenommen. |
| Kursdateien | Die sieben ursprünglichen Docker-/Nginx-/Template-Dateien bleiben unverändert. |
| Patch | Auf separaten LF- und CRLF-Arbeitskopien des Ausgangsstands geprüft; anschließender Dateivergleich einschließlich PNG. |

Die SMTP-Grenze wird bei Fehlerprüfungen simuliert. Erfolgsmails bleiben im
Speicher; es wurde keine echte Mail versendet. Im Worker-Testaufbau wurde zunächst
ein fehlender Konfigurationseintrag für die isolierte Testqueue korrigiert.
Die finale Prüfung ist vollständig bestanden.

### Lokaler Nachweis unter Windows

Der Patch wurde unter Windows 10.0.26300.10248 angewendet. Git meldete sechs
nachgestellte Leerzeichen in der übernommenen Kurslizenz. Die Übernahme war
erfolgreich. Docker Compose meldete alle vier Dienste als laufend und
PostgreSQL als healthy.

| Prüfung | Lokales Ergebnis |
| --- | --- |
| Django-Systemcheck und Migrationen | Keine Fehler, keine Modelländerungen erkannt. |
| Django-Tests | 48 Tests in 5,390 Sekunden bestanden, einschließlich der RQ-Worker-Tests. Die PostgreSQL-Testdatenbank wurde angelegt und entfernt. |
| Zeilenabdeckung | 257 von 257 Anweisungen ausgeführt, 100 %. |
| Zweigabdeckung | 25 von 26 Zweigen ausgeführt, 96,2 %. Offen bleibt manage.py, 16->exit. |
| Kombinierte Coverage | 99 % in der Konsolenausgabe. |
| Ruff | Lint bestanden, 51 Dateien bereits korrekt formatiert. |

Der echte IONOS-Versand, die Darstellung im Mailclient und der vollständige
Registrierungsablauf im Browser stehen noch aus.

## 11.12.2026 · P02c, Registrierung

Ausgangspunkt ist GitHub-Revision 15dcb9a. Der Komponentenlauf verwendet
Python 3.12.16 auf Alpine, Django 5.2.20, PostgreSQL 19.0, Redis 8.12.1 und RQ 3.0.1.

| Prüfung | Ergebnis |
| --- | --- |
| TDD-Rotphase | Die acht ersten Registrierungstests scheitern an der noch fehlenden Route. Die 48 vorhandenen Tests bestehen. |
| Django-Tests | 58 Tests in 13,126 Sekunden bestanden, davon zehn neue Tests. |
| Registrierung bis Aktivierung | 201 enthält nur Account-ID, E-Mail und Aktivierungstoken. Das Passwort ist gehasht, das Konto inaktiv und der Response enthält keine Cookies. Der echte Redis-Job erzeugt eine Mail im Speicher. Der Link enthält denselben Token und aktiviert das Konto über die API. |
| Ungültige Eingaben | Fehlende oder falsch typisierte Felder, ungültige E-Mail, schwache oder abweichende Passwörter und kaputtes JSON liefern einen allgemeinen 400-Fehler ohne Job. |
| Datenbank | Doppelte E-Mail-Adressen führen zu 400. Ein anderer Constraint-Fehler wird weitergegeben und erzeugt keinen Mailjob. |
| Origin | Fehlende, abweichende oder `null`-Origins liefern 403. OPTIONS und CORS-Preflight vom konfigurierten Origin bleiben möglich. |
| Redis-Fehler und Wiederaufnahme | Ein simulierter Redis-Verbindungsfehler beim Enqueue liefert 503. Das Konto bleibt inaktiv. Die protokollierte Konto-ID ermöglicht das erneute Einreihen und einen erfolgreichen Versand im Test. |
| Coverage | 335 von 335 Anweisungen ausgeführt, 100 % Zeilenabdeckung. 37 von 38 Zweigen ausgeführt, 97,4 %. Kombiniert zeigt die Konsole 99 %. |
| Checks | Systemcheck, Migrationsprüfung, Ruff und Grenze von 14 Zeilen pro Funktionskörper bestanden. |
| Patch | Auf LF- und CRLF-Arbeitskopien von 15dcb9a geprüft. |

### Lokaler Nachweis unter Windows

Der Patch wurde unter Windows 10.0.26300.10248 angewendet. Docker Compose meldete
alle vier Dienste als laufend und PostgreSQL als healthy.

| Prüfung | Lokales Ergebnis |
| --- | --- |
| Django-Systemcheck und Migrationen | Keine Fehler, keine Modelländerungen erkannt. |
| Django-Tests | 58 Tests in 7,261 Sekunden bestanden. Die PostgreSQL-Testdatenbank wurde angelegt und entfernt. |
| Zeilenabdeckung | 335 von 335 Anweisungen ausgeführt, 100 %. |
| Zweigabdeckung | 37 von 38 Zweigen ausgeführt, 97,4 %. Offen bleibt manage.py, 16->exit. |
| Kombinierte Coverage | 99 % in der Konsolenausgabe. |
| Ruff | Lint bestanden, 55 Dateien bereits korrekt formatiert. |

Der Browserlauf mit dem Kursfrontend und der Versand über IONOS stehen noch aus.

## 11.12.2026 · P03a, E-Mail-Login

Der Komponentenlauf setzt auf GitHub-Revision bb4cc14 auf und verwendet
Python 3.12.16 auf Alpine, Django 5.2.20, PostgreSQL 19.0 und Redis 8.12.1.

| Prüfung | Ergebnis |
| --- | --- |
| TDD-Rotphase | Die sieben neuen Login-Tests scheitern zunächst an der fehlenden Route. Die 58 vorhandenen Tests bestehen. |
| Django-Tests | 65 Tests in 14,086 Sekunden bestanden. |
| Loginvertrag | Aktiver Account mit richtigen Zugangsdaten erhält 200, E-Mail in user.username und zwei gültige JWT-Cookies. Groß-/Kleinschreibung der E-Mail und Leerzeichen im Passwort geprüft. |
| Cookie-Attribute | Host-only, HttpOnly, SameSite=Lax und Path=/api/ geprüft. Access 30 Minuten, Refresh sieben Tage. Secure wird bei aktivierter Einstellung gesetzt. Der Refresh ist als OutstandingToken erfasst. |
| Fehler und Origin | Falsche oder ungültige Daten und inaktive Konten liefern 401 ohne JWTs. Fehlender, abweichender und null-Origin liefern 403. CORS-Preflight und Origin-Header am Erfolg geprüft. |
| Coverage | 384 von 384 Anweisungen ausgeführt, 100 % Zeilenabdeckung. 41 von 42 Zweigen ausgeführt, 97,6 %. Kombiniert zeigt die Konsole 99 %. |
| Checks | Systemcheck, Migrationsprüfung, Ruff und Grenze von 14 Zeilen pro Funktionskörper bestanden. |
| Patch | Auf LF- und CRLF-Arbeitskopien von bb4cc14 geprüft. |

### Lokaler Nachweis unter Windows

Der Patch wurde unter Windows 10.0.26300.10248 angewendet. Docker Compose meldete
alle vier Dienste als laufend und PostgreSQL als healthy.

| Prüfung | Lokales Ergebnis |
| --- | --- |
| Django-Systemcheck und Migrationen | Keine Fehler, keine Modelländerungen erkannt. |
| Django-Tests | 65 Tests in 8,798 Sekunden bestanden. Die PostgreSQL-Testdatenbank wurde angelegt und entfernt. |
| Zeilenabdeckung | 384 von 384 Anweisungen ausgeführt, 100 %. |
| Zweigabdeckung | 41 von 42 Zweigen ausgeführt, 97,6 %. Offen bleibt manage.py, 16->exit. |
| Kombinierte Coverage | 99 % in der Konsolenausgabe. |
| Ruff | Lint bestanden, 58 Dateien bereits korrekt formatiert. |

Der Browsertest mit dem Kursfrontend steht noch aus. Refresh, Logout und
geschützte Folgeanfragen werden in P03b und P03c geprüft.

## 11.12.2026 · P03b, Token-Refresh und Access-Cookie

Der Komponentenlauf setzt auf GitHub-Revision 178cb29 auf und verwendet
Python 3.12.16 auf Alpine, Django 5.2.20, PostgreSQL 19.0 und Redis 8.12.1.

| Prüfung | Ergebnis |
| --- | --- |
| TDD-Rotphase | Die acht neuen Tests scheitern zunächst an der fehlenden Refresh-Route. Die 65 vorhandenen Tests bestehen. |
| Django-Tests | 73 Tests in 14,891 Sekunden bestanden. |
| Login bis Refresh | Nach Ablauf des Access-Cookies liefert die geschützte Test-Route 401. Ein gültiger Refresh führt zu 200 und erneuert den Access-Cookie. Der Zugriff auf dieselbe Route gelingt wieder. |
| Refresh-Vertrag | Das JSON-Feld access und der Cookie enthalten denselben neuen Token. Nur der Access-Cookie wird gesetzt. Der ursprüngliche Refresh behält seine Laufzeit und bleibt erneut verwendbar. |
| Ablehnung | Fehlender Cookie liefert 400. Ungültige, abgelaufene, gesperrte oder falsche Token-Typen und inaktive oder gelöschte Konten liefern 401. Falscher Origin liefert 403, CORS-Preflight bleibt möglich. |
| Geschützte Views | DRF-Standardauthentifizierung akzeptiert ausschließlich den Access-Cookie. Authorization-Header und Refresh-Cookie genügen nicht. Deaktivierte Konten verlieren den Zugriff. |
| Coverage | 417 von 417 Anweisungen ausgeführt, 100 % Zeilenabdeckung. 45 von 46 Zweigen ausgeführt, 97,8 %. Kombiniert zeigt die Konsole 99 %. |
| Checks | Systemcheck, Migrationsprüfung, Ruff und Grenze von 14 Zeilen pro Funktionskörper bestanden. |
| Patch | Auf LF- und CRLF-Arbeitskopien von 178cb29 geprüft. |

### Lokaler Nachweis unter Windows

Docker Compose meldete alle vier Dienste als laufend und PostgreSQL als healthy.

| Prüfung | Lokales Ergebnis |
| --- | --- |
| Django-Systemcheck und Migrationen | Keine Fehler, keine Modelländerungen erkannt. |
| Django-Tests | 73 Tests in 9,432 Sekunden bestanden. Die PostgreSQL-Testdatenbank wurde angelegt und entfernt. |
| Zeilenabdeckung | 417 von 417 Anweisungen ausgeführt, 100 %. |
| Zweigabdeckung | 45 von 46 Zweigen ausgeführt, 97,8 %. Offen bleibt manage.py, 16->exit. |
| Kombinierte Coverage | 99 % in der Konsolenausgabe. |
| Ruff | Lint bestanden, 61 Dateien bereits korrekt formatiert. |

Der Browsertest mit dem Kursfrontend steht noch aus. Die geschützte Prüfroute
existiert nur im Test.

## 12.12.2026 · P03c, Logout und Refresh-Blacklist

Der Komponentenlauf setzt auf GitHub-Revision 97ea01b auf und verwendet
Python 3.12.16 auf Alpine, Django 5.2.20, PostgreSQL 19.0 und Redis 8.12.1.

| Prüfung | Ergebnis |
| --- | --- |
| TDD-Rotphase | Die sechs neuen Tests scheitern zunächst an der fehlenden Logout-Route. Die 73 vorhandenen Tests bestehen. |
| Django-Tests | 79 Tests in 14,955 Sekunden bestanden. |
| Logout-Vertrag | Nach Login liefert Logout mit gültigem Refresh 200 und die dokumentierte JSON-Antwort. Ein abgelaufener Access-Token blockiert die Abmeldung nicht. |
| Blacklist | Der gesperrte Refresh liefert am Refresh-Endpunkt 401. Ein anderer Refresh desselben Kontos wird nicht gesperrt. |
| Cookie-Ablauf | Beide Cookies erhalten Max-Age=0, den Pfad /api/ und passende Attribute für HTTP und HTTPS. Danach liefert Refresh ohne Token 400. |
| Fehler und Origin | Fehlender, ungültiger, abgelaufener, falsch typisierter oder bereits gesperrter Refresh liefert 400 und lässt beide Cookies ablaufen. Verbotener Origin liefert 403 vor Cookie-Änderung und Sperrung. CORS-Preflight bleibt möglich. |
| Coverage | 441 von 441 Anweisungen ausgeführt, 100 % Zeilenabdeckung. 47 von 48 Zweigen ausgeführt, 97,9 %. Die Konsole zeigt 99 % kombiniert. |
| Checks | Systemcheck, Migrationsprüfung, Ruff und Grenze von 14 Zeilen pro Funktionskörper bestanden. |
| Patch | Auf LF- und CRLF-Arbeitskopien von 97ea01b geprüft. |

### Lokaler Nachweis unter Windows

Docker Compose meldete alle vier Dienste als laufend und PostgreSQL als healthy.

| Prüfung | Lokales Ergebnis |
| --- | --- |
| Django-Systemcheck und Migrationen | Keine Fehler, keine Modelländerungen erkannt. |
| Django-Tests | 79 Tests in 10,115 Sekunden bestanden. Die PostgreSQL-Testdatenbank wurde angelegt und entfernt. |
| Zeilenabdeckung | 441 von 441 Anweisungen ausgeführt, 100 %. |
| Zweigabdeckung | 47 von 48 Zweigen ausgeführt, 97,9 %. Offen bleibt manage.py, 16->exit. |
| Kombinierte Coverage | 99 % in der Konsolenausgabe. |
| Ruff | Lint bestanden, 62 Dateien bereits korrekt formatiert. |

Der Browsertest mit dem Kursfrontend steht noch aus.

## 12.12.2026 · P04a, Passwortbestätigung

Der Komponentenlauf setzt auf GitHub-Revision 9fa2024 auf und verwendet
Python 3.12.16 auf Alpine, Django 5.2.20, PostgreSQL 19.0 und Redis 8.12.1.

| Prüfung | Ergebnis |
| --- | --- |
| TDD-Rotphase | Die neue Testdatei scheitert zunächst am noch fehlenden Reset-Generator. Die 79 vorhandenen Tests bestehen. |
| Django-Tests | 88 Tests in 15,846 Sekunden bestanden. |
| Passwortwechsel | Der gültige Link ersetzt den Passwort-Hash und liefert 200 ohne Cookies. Danach gelingt der Login nur mit dem neuen Passwort. Ein zweiter Aufruf mit demselben Link liefert 400. |
| Linkprüfung | Ungültige UID, manipulierte Tokens, abgelaufene Links, fremde Konten, andere Token-Zwecke und geänderte E-Mail liefern 400. Inaktive Konten und Konten ohne verwendbares Passwort sind ausgeschlossen. |
| Laufzeit | Ein Link ist nach genau einer Stunde gültig. Eine Sekunde später ist er abgelaufen. |
| Eingaben und Origin | Fehlerhafte Eingaben liefern 400 und verbrauchen den Link nicht. Fehlender oder verbotener Origin liefert 403, CORS-Preflight bleibt möglich. |
| Parallele Anfragen | Zwei Anfragen mit demselben Link und unterschiedlichen Passwörtern liefern einmal 200 und einmal 400. Gespeichert wird das Passwort der erfolgreichen Anfrage. |
| Coverage | 486 von 486 Anweisungen ausgeführt, 100 % Zeilenabdeckung. 51 von 52 Zweigen ausgeführt, 98,1 %. Die Konsole zeigt 99 % kombiniert. |
| Checks | Systemcheck, Migrationsprüfung, Ruff und Grenze von 14 Zeilen pro Funktionskörper bestanden. |
| Patch | Auf LF- und CRLF-Arbeitskopien von 9fa2024 geprüft. |

### Lokaler Nachweis unter Windows

Docker Compose meldete alle vier Dienste als laufend und PostgreSQL als healthy.

| Prüfung | Lokales Ergebnis |
| --- | --- |
| Django-Systemcheck und Migrationen | Keine Fehler, keine Modelländerungen erkannt. |
| Django-Tests | 88 Tests in 10,558 Sekunden bestanden. Die PostgreSQL-Testdatenbank wurde angelegt und entfernt. |
| Zeilenabdeckung | 486 von 486 Anweisungen ausgeführt, 100 %. |
| Zweigabdeckung | 51 von 52 Zweigen ausgeführt, 98,1 %. Offen bleibt manage.py, 16->exit. |
| Kombinierte Coverage | 99 % in der Konsolenausgabe. |
| Ruff | Lint bestanden, 65 Dateien bereits korrekt formatiert. |

Der vollständige Ablauf vom Anfordern der Reset-Mail bis zum Passwortwechsel
folgt mit P04b und P04c.

## 12.12.2026 · P04b, Reset-Anfrage und Reset-Mail

Der Komponentenlauf setzt auf GitHub-Revision 287e1ab auf und verwendet
Python 3.12.16 auf Alpine, Django 5.2.20, PostgreSQL 19.0 und Redis 8.12.1.

| Prüfung | Ergebnis |
| --- | --- |
| TDD-Rotphase | Die neue Testdatei scheitert zunächst an der noch fehlenden Aufgabe für den Reset-Versand. Die 88 vorhandenen Tests bestehen. |
| Django-Tests | 96 Tests in 16,315 Sekunden bestanden. |
| Reset-Ablauf | Der Endpunkt reiht einen realen Redis-Job ein. Der ausgeführte Job hinterlegt die Mail im Testspeicher. Der Link führt zur Kursseite, wechselt das Passwort über die API und ist danach ungültig. |
| Mail | Empfänger, Betreff, Plain Text, HTML, eingebettetes Logo und Frist von einer Stunde geprüft. |
| Antwort und Versand | Unbekannte, inaktive und nicht nutzbare Konten erhalten dieselbe 200-Antwort ohne Job. Redis-Ausfall lässt den öffentlichen Response unverändert. Temporäre SMTP-Fehler führen zu bis zu drei Wiederholungen, dauerhafte Fehler werden ohne Originalantwort protokolliert. |
| Verzögerter Job | Abgelaufene Links, geänderte E-Mail oder Passwörter sowie gelöschte oder deaktivierte Konten führen zu keinem Versand. |
| Origin und Eingabe | Verbotene Origins liefern 403. Ungültige Eingaben liefern 400. CORS-Preflight bleibt möglich. |
| Coverage | 533 von 533 Anweisungen ausgeführt, 100 % Zeilenabdeckung. 57 von 58 Zweigen ausgeführt, 98,3 %. Die Konsole zeigt 99 % kombiniert. |
| Checks | Systemcheck, Migrationsprüfung, Ruff und Grenze von 14 Zeilen pro Funktionskörper bestanden. |
| Patch | Auf LF- und CRLF-Arbeitskopien von 287e1ab geprüft. |

### Lokaler Nachweis unter Windows

Docker Compose meldete alle vier Dienste als laufend und PostgreSQL als healthy.

| Prüfung | Lokales Ergebnis |
| --- | --- |
| Django-Systemcheck und Migrationen | Keine Fehler, keine Modelländerungen erkannt. |
| Django-Tests | 96 Tests in 11,197 Sekunden bestanden. Die PostgreSQL-Testdatenbank wurde angelegt und entfernt. |
| Zeilenabdeckung | 533 von 533 Anweisungen ausgeführt, 100 %. |
| Zweigabdeckung | 57 von 58 Zweigen ausgeführt, 98,3 %. Offen bleibt manage.py, 16->exit. |
| Kombinierte Coverage | 99 % in der Konsolenausgabe. |
| Ruff | Lint bestanden, 66 Dateien bereits korrekt formatiert. |

Versand über IONOS und Browsertest mit dem Kursfrontend folgen in P04c.

## 14.12.2026 · P04c, Kursfrontend und IONOS

Manueller Test unter Windows mit Docker Desktop auf Basis von `edea941`. Das
Kursfrontend lief lokal auf 127.0.0.1:5500 und nutzte die API auf 127.0.0.1:8000.

| Prüfung | Beobachtung |
| --- | --- |
| Aktivierung mit Console-Backend | Der RQ-Job schrieb die Aktivierungsmail ins Docker-Protokoll. Die Kursseite bestätigte die Aktivierung. |
| Reset mit Console-Backend | Reset-Mail im Protokoll gefunden. Link zeigte das Passwortformular. Änderung wurde bestätigt. Das alte Passwort wurde abgelehnt, der Login mit dem neuen gelang. |
| SMTP-Test | IONOS Webmail war erreichbar. Der erste Versand scheiterte mit SMTP 535, weil der SMTP-Benutzer in der lokalen Konfiguration noch ein Platzhalter war. Nach Korrektur und Neuerstellung des Backend-Containers meldete Django eine versendete Nachricht. Die Testmail wurde im Postfach bestätigt. |
| IONOS und Kursfrontend | Registrierung mit der Testpostfachadresse, Aktivierung und Login waren erfolgreich. Nach dem Reset wurde der Login erneut bestätigt. |

Der vollständige Browserlauf mit Logout und der Vergleich der Maildarstellung
auf schmalen Geräten bleiben für die spätere Abnahme offen. Mailadresse,
Passwörter und Links gehören nicht in dieses Protokoll.

## 14.12.2026 · P05a, Videodatenmodell

Der Komponentenlauf setzt auf GitHub-Revision b78e5cf auf und verwendet
Python 3.12.16 auf Alpine, Django 5.2.20, PostgreSQL 19.0 und Redis 8.12.1.

| Prüfung | Ergebnis |
| --- | --- |
| TDD-Rotphase | Die neue Testdatei scheitert zunächst am fehlenden Modellmodul. Die 96 vorhandenen Tests bestehen. |
| Django-Tests | 101 Tests in 16,431 Sekunden bestanden. |
| Migration | `video_app.0001_initial` auf einer frischen PostgreSQL-Datenbank angewendet. Migrationsprüfung meldet keine offenen Modelländerungen. |
| Video und Kategorie | Jedes Video gehört zu einer Kategorie und startet als Pending. PostgreSQL lehnt leere Namen, leere Titel, doppelte Kategorienamen und unbekannte Statuswerte ab. Belegte Kategorien sind vor dem Löschen geschützt. |
| Sortierung | Neuere Videos kommen zuerst. Bei gleichem Erstellungsdatum entscheidet der höhere Primärschlüssel. |
| Coverage | 561 von 561 Anweisungen ausgeführt, 100 % Zeilenabdeckung. 57 von 58 Zweigen ausgeführt, 98,3 %. Die Konsole zeigt 99 % kombiniert. |
| Checks | Systemcheck, Migrationsprüfung, Ruff und Grenze von 14 Zeilen pro Funktionskörper bestanden. |
| Patch | Auf LF- und CRLF-Arbeitskopien von b78e5cf geprüft. |

### Lokaler Nachweis unter Windows

| Prüfung | Lokales Ergebnis |
| --- | --- |
| Migration | `video_app.0001_initial` in Docker angewendet. Migrationsprüfung meldet keine offenen Modelländerungen. |
| Django-Tests | 101 Tests in 11,497 Sekunden bestanden. Die PostgreSQL-Testdatenbank wurde angelegt und entfernt. |
| Systemcheck | Im Testlauf ohne Befund. |
| Zeilenabdeckung | 561 von 561 Anweisungen ausgeführt, 100 %. |
| Zweigabdeckung | 57 von 58 Zweigen ausgeführt, 98,3 %. Offen bleibt manage.py, 16->exit. |
| Kombinierte Coverage | 99 % in der Konsolenausgabe. |
| Ruff | Lint bestanden, 71 Dateien bereits korrekt formatiert. |

Dateispeicherung, Upload-Validierung und Admin-Upload folgen in P05b und P05c.

## 14.12.2026 · P05b, Videodateien

Der Komponentenlauf setzt auf 692941c auf und verwendet Python 3.12.16 auf
Alpine, Django 5.2.20, PostgreSQL 19.0, Redis 8.12.1 und FFprobe 8.1.4.

| Prüfung | Ergebnis |
| --- | --- |
| TDD-Rotphase | Die neue Testdatei scheitert zunächst am fehlenden Validierungsmodul. Die 101 vorhandenen Tests bestehen. |
| Django-Tests | 113 Tests in 16,437 Sekunden bestanden. |
| Migration | `video_app.0002_video_thumbnail_video_video_file` auf PostgreSQL angewendet. Migrationsprüfung meldet keine offenen Modelländerungen. |
| Speicherung | Quelle und Thumbnail verwenden Pfade mit Video-ID. Die Quelle hat keine öffentliche URL. Die Datei wird für die Prüfung nur bei einem In-Memory-Upload kurzzeitig auf die Festplatte kopiert. |
| Upload-Prüfung | Endung, Container, Videospur, Dauer, Dateigröße, Rotation und Mindesthöhe geprüft. FFprobe-Fehler und Timeout liefern Validierungsfehler. |
| FFprobe mit Testdateien | Sechs synthetische Dateien geprüft. Angenommen wurden eine 1080p-MP4 ohne Ton und eine auf 1080 Pixel sichtbare Höhe gedrehte MP4. Abgelehnt wurden zwei zu niedrige Videos, eine umbenannte MOV-Datei und eine MP4 mit reiner Tonspur. |
| Coverage | 648 von 648 Anweisungen und 83 von 84 Zweigen ausgeführt. Die Konsole zeigt 99 % kombiniert. |
| Checks | Systemcheck, Migrationsprüfung, Ruff und Grenze von 14 Zeilen pro Funktionskörper bestanden. |
| Patch | Auf LF- und CRLF-Arbeitskopien von 692941c geprüft. |

### Lokaler Nachweis unter Windows

| Prüfung | Lokales Ergebnis |
| --- | --- |
| Migration | `video_app.0002_video_thumbnail_video_video_file` erfolgreich angewendet. Migrationsprüfung meldet keine offenen Modelländerungen. |
| Django-Tests | 113 Tests in 11,489 Sekunden bestanden. Die PostgreSQL-Testdatenbank wurde angelegt und entfernt. |
| Systemcheck | Im Testlauf ohne Befund. |
| Coverage | 648 von 648 Anweisungen und 83 von 84 Zweigen ausgeführt. Die Konsole zeigt 99 % kombiniert. |
| Ruff | Lint bestanden, 74 Dateien bereits korrekt formatiert. |

Der Upload im Admin folgt in P05c.

## 14.12.2026 · P05c, Video-Upload im Admin

Der Komponentenlauf setzt auf 5bf5a39 auf und verwendet Python 3.12.16 auf
Alpine, Django 5.2.20, PostgreSQL 19.0, Redis 8.12.1 und FFprobe 8.1.4.

| Prüfung | Ergebnis |
| --- | --- |
| TDD-Rotphase | Der neue Admin-Testblock scheitert zunächst an der fehlenden Admin-URL für Videos. Die 113 vorhandenen Tests bestehen. |
| Django-Tests | 121 Tests in 18,075 Sekunden bestanden. |
| Admin mit FFprobe | Über die Admin-Ansicht und mit CSRF-Prüfung wurde eine Kategorie angelegt. Eine synthetische 720p-Datei wurde mit Feldfehler abgelehnt. Eine 1080p-Datei wurde privat gespeichert und das Video blieb Pending. |
| Bestand und Fehler | Ein vorhandener Datensatz ohne Quelle kann seine erste MP4 erhalten. Metadatenänderungen behalten die Datei. Schlägt das Speichern des Dateiverweises fehl, wird die neue Quelldatei entfernt und die Datenbanktransaktion zurückgerollt. |
| Berechtigungen und Speicherung | Upload ohne Admin-Berechtigung oder CSRF-Token abgelehnt. Die Quelle erscheint ohne Download-Link. Videos mit Dateien sind vor dem Löschen geschützt, bis P06 die Bereinigung ergänzt. |
| Coverage | 702 von 702 Anweisungen und 93 von 94 Zweigen ausgeführt. Die Konsole zeigt 99 % kombiniert. |
| Checks | Systemcheck, Migrationsprüfung, Ruff und Grenze von 14 Zeilen pro Funktionskörper bestanden. |
| Patch | Auf LF- und CRLF-Arbeitskopien von 5bf5a39 geprüft. |

### Lokaler Nachweis unter Windows

| Prüfung | Lokales Ergebnis |
| --- | --- |
| Kategorie | Kategorie `Test` im Django Admin angelegt. |
| 1080p-Upload | Synthetische MP4 im Admin gespeichert. Der Status war Pending. |
| 720p-Upload | Admin zeigte am Upload-Feld an, dass die Video-Höhe mindestens 1080 Pixel betragen muss. |
| Django-Tests | 121 Tests in 13,243 Sekunden bestanden. Die PostgreSQL-Testdatenbank wurde angelegt und entfernt. |
| Systemcheck und Migrationsprüfung | Systemcheck im Testlauf ohne Befund. Keine offenen Modelländerungen. |
| Coverage | 702 von 702 Anweisungen und 93 von 94 Zweigen ausgeführt. Die Konsole zeigt 99 % kombiniert. |
| Ruff | Lint bestanden, 76 Dateien bereits korrekt formatiert. |

## 14.12.2026 · P06a, HLS-Konvertierung

Der Komponentenlauf setzt auf 3a4cc8b auf und verwendet Python 3.12.16 auf
Alpine, Django 5.2.20, PostgreSQL 19.0, Redis 8.12.1 und FFmpeg 8.1.4.

| Prüfung | Ergebnis |
| --- | --- |
| TDD-Rotphase | Die neue Testdatei scheitert zunächst am fehlenden Konvertierungsmodul. Die 121 vorhandenen Tests bestehen. |
| Django-Tests | 130 Tests in 17,209 Sekunden bestanden. |
| FFmpeg mit Ton | Ein synthetischer 13-Sekunden-Clip erzeugte in 480p, 720p und 1080p H.264-Video, AAC-Ton und drei MPEG-TS-Segmente von 6, 6 und 1 Sekunde. Alle Playlists wurden mit FFmpeg vollständig dekodiert. |
| FFmpeg ohne Ton | Gedrehter Clip und Einbild-Clip lieferten je Auflösung eine dekodierbare einsekündige Variante ohne Ton. Seitenverhältnis und gerade Breite mit FFprobe geprüft. |
| Thumbnail | Alle drei Testquellen lieferten ein lesbares JPEG. Der Einbild-Clip verwendet das erste Bild, wenn die Suche bei zehn Prozent kein Bild liefert. |
| Fehlerfälle | Ungültige Quellen, unvollständige Playlists, fehlerhafte Segmentpfade, fehlende Ausgaben und FFmpeg-Fehler geprüft. Ein bereits vorhandenes Zielverzeichnis und die Originaldatei werden nicht überschrieben. |
| Coverage | 786 von 786 Anweisungen und 109 von 110 Zweigen ausgeführt. Die Konsole zeigt 99 % kombiniert. |
| Checks | Systemcheck, Migrationsprüfung, Ruff und Grenze von 14 Zeilen pro Funktionskörper bestanden. |
| Patch | Auf LF- und CRLF-Arbeitskopien von 3a4cc8b geprüft. |

Die gemessenen Segmentlängen stammen aus den Testdateien.

### Lokaler Nachweis unter Windows

| Prüfung | Lokales Ergebnis |
| --- | --- |
| FFmpeg-Konvertierung | Das im Admin hochgeladene 1080p-Testvideo erzeugte in Docker für 480p, 720p und 1080p jeweils `index.m3u8` und `000.ts`. Die Ausgabe enthielt auch `thumbnail.jpg`. |
| Django-Tests | 130 Tests in 13,361 Sekunden bestanden. Die PostgreSQL-Testdatenbank wurde angelegt und entfernt. |
| Systemcheck und Migrationsprüfung | Systemcheck im Testlauf ohne Befund. Keine offenen Modelländerungen. |
| Coverage | 786 von 786 Anweisungen und 109 von 110 Zweigen ausgeführt. Die Konsole zeigt 99 % kombiniert und 100 % für das Konvertierungsmodul. |
| Ruff | Lint bestanden, 78 Dateien bereits korrekt formatiert. |

Verarbeitung über RQ und Wiedergabe im Kursfrontend folgen.

## 14.12.2026 · P06b, Videoverarbeitung über RQ

Der Komponentenlauf setzt auf a17d8ed auf und verwendet Python 3.12.16 auf
Alpine, Django 5.2.20, PostgreSQL 19.0, Redis 8.12.1, RQ 3.0.1 und FFmpeg 8.1.4.

| Prüfung | Ergebnis |
| --- | --- |
| TDD-Rotphase | Die neue Testdatei scheitert zunächst am fehlenden Auftragsmodul. Die 130 vorhandenen Tests bestehen. |
| Migration | `video_app.0003_video_processing_id` angewendet. Migrationsprüfung meldet keine offenen Modelländerungen. |
| Admin, Redis und FFmpeg | Synthetisches MP4 im Admin hochgeladen. Die `default`-Queue nahm nach dem Commit einen Job an. Der echte RQ-Worker erzeugte drei HLS-Varianten und das JPEG und setzte Ready. |
| Transaktionen und Generationen | Rollback verhindert das Einreihen. Doppeltes Speichern erzeugt keinen weiteren Auftrag. Alte und bereits beanspruchte Generationen werden übersprungen. |
| Fehler und Wiederholung | Redis-Fehler, permanente Konvertierungsfehler und Publikationsfehler setzen Failed. Temporäre Betriebssystemfehler erlauben drei Wiederholungen. Worker-Timeout und abrupter Prozessabbruch setzen Failed und entfernen Teilergebnisse. |
| Django-Tests | 141 Tests in 19,252 Sekunden bestanden. |
| Coverage | 921 von 927 Anweisungen und 139 von 144 Zweigen ausgeführt. Die Konsole zeigt 99 % kombiniert. |
| Checks | Systemcheck, Migrationsprüfung, Ruff und Grenze von 14 Zeilen pro Funktionskörper bestanden. |
| Patch | Auf LF- und CRLF-Arbeitskopien von a17d8ed geprüft. |

### Lokaler Nachweis unter Windows

| Prüfung | Lokales Ergebnis |
| --- | --- |
| Migration | `video_app.0003_video_processing_id` erfolgreich angewendet. Migrationsprüfung meldet keine offenen Modelländerungen. |
| Admin und Worker | Backend-Container neu gestartet. Das vorhandene Pending-Testvideo im Admin gespeichert. Der Status wechselte auf Ready. |
| Django-Tests | 141 Tests in 14,649 Sekunden bestanden. Die PostgreSQL-Testdatenbank wurde angelegt und entfernt. |
| Systemcheck | Im Testlauf ohne Befund. |
| Coverage | 921 von 927 Anweisungen und 139 von 144 Zweigen ausgeführt. Die Konsole zeigt 99 % kombiniert. |
| Ruff | Lint bestanden, 82 Dateien bereits korrekt formatiert. |

Die Wiedergabe im Kursfrontend folgt mit den Streaming-Endpunkten in P07.

## 14.12.2026 · P06c, Wiederholung und Dateibereinigung

Der Komponentenlauf setzt auf 6497e06 auf und verwendet Python 3.12.16 auf
Alpine, Django 5.2.20, PostgreSQL 19.0, Redis 8.12.1, RQ 3.0.1 und FFmpeg 8.1.4.

| Prüfung | Ergebnis |
| --- | --- |
| TDD-Rotphase | Die neue Testdatei scheitert zunächst am fehlenden Wartungsmodul. Die 141 vorhandenen Tests bestehen. |
| Admin, Redis und FFmpeg | Ein simulierter Konvertierungsfehler setzte das Testvideo auf Failed. Die Admin-Aktion vergab eine neue UUID. Der echte RQ-Worker konvertierte die Quelle mit FFmpeg und setzte Ready. Nach dem Löschen entfernte RQ die HLS-Dateien, die Originaldatei und das Thumbnail. |
| Wiederholung | Ein vorhandener Pending-Auftrag wird übersprungen. Ein Pending-Video ohne Auftrag lässt sich neu einreihen. Benutzer mit reiner Leseberechtigung können keine Wiederholung anfordern. |
| Löschen und Bereinigung | Processing sperrt das Löschen. Ein nach dem Löschen gestarteter Pending-Job überspringt den fehlenden Datensatz. Rollback erhält die Dateien. Nach Redis-Ausfall beim Einreihen entfernt der Callback die Dateien lokal. Dateien eines anderen Videos bleiben erhalten. |
| Django-Tests | 149 Tests in 21,898 Sekunden bestanden. |
| Coverage | 998 von 1008 Anweisungen und 151 von 158 Zweigen ausgeführt. Die Konsole zeigt 99 % kombiniert. |
| Checks | Systemcheck, Migrationsprüfung, Ruff und Grenze von 14 Zeilen pro Funktionskörper bestanden. |
| Patch | Auf LF- und CRLF-Arbeitskopien von 6497e06 geprüft. |

### Lokaler Nachweis unter Windows

| Prüfung | Lokales Ergebnis |
| --- | --- |
| Wiederholung im Admin | Für ein separates 1080p-Testvideo wurde Failed simuliert. Die Admin-Aktion startete die Verarbeitung erneut. Das Video erreichte Ready. |
| Löschen und Bereinigung | Der Datensatz verschwand nach dem Löschen aus dem Admin. Das private Videoverzeichnis und das zugehörige Thumbnail waren anschließend entfernt. |
| Django-Tests | 149 Tests in 16,822 Sekunden bestanden. Die PostgreSQL-Testdatenbank wurde angelegt und entfernt. |
| Systemcheck und Migrationsprüfung | Systemcheck im Testlauf ohne Befund. Keine offenen Modelländerungen. |
| Coverage | 998 von 1008 Anweisungen und 151 von 158 Zweigen ausgeführt. Die Konsole zeigt 99 % kombiniert. |
| Ruff | Lint bestanden, 84 Dateien bereits korrekt formatiert. |

## 14.12.2026 · P07a, Videoliste

Der Komponentenlauf setzt auf 3bce417 auf und verwendet Python 3.12.16 auf
Alpine, Django 5.2.20, PostgreSQL 19.0 und Redis 8.12.1. Die Erwartungen an
das Antwortformat wurden mit dem Kursfrontend an Revision eec23e0 abgeglichen.

| Prüfung | Ergebnis |
| --- | --- |
| TDD-Rotphase | Die sieben neuen Tests scheitern zunächst an der noch fehlenden Video-Route. Die 149 vorhandenen Tests bestehen. |
| Anmeldung | Der Login setzt den Access-Cookie. Die Videoliste akzeptiert ihn und liefert beim konfigurierten Frontend-Origin die CORS-Header für Cookies. |
| Antwortformat | Ausschließlich Ready-Videos, neueste zuerst, bei gleichem Zeitstempel höhere ID zuerst. Die JSON-Felder stimmen mit dem Vertrag überein. Kategorie als Name, Thumbnail als absolute URL und Datum als UTC-Zeitstempel. |
| Leere Liste und Rechte | Ohne fertige Videos kommt `[]`. Fehlende, abgelaufene, ungültige oder falsche Cookies und ein reiner Bearer-Header liefern 401. POST liefert 405. |
| Abfrage und Fehler | Der Katalog lädt die Kategorien in derselben Datenbankabfrage. Ein Fehler beim Laden liefert 500 mit einer allgemeinen JSON-Meldung. |
| Django-Tests | 156 Tests in 21,890 Sekunden bestanden. |
| Coverage | 1032 von 1042 Anweisungen und 151 von 158 Zweigen ausgeführt. Die Konsole zeigt 99 % kombiniert. |
| Checks | Systemcheck, Migrationsprüfung und Ruff bestanden. |
| Patch | Auf LF- und CRLF-Arbeitskopien von 3bce417 geprüft. |

### Lokaler Nachweis unter Windows

| Prüfung | Lokales Ergebnis |
| --- | --- |
| Kursfrontend | Nach Anmeldung war das Ready-Testvideo mit Titel und Thumbnail in der Kategorie Test sichtbar. |
| Django-Tests | 156 Tests in 17,312 Sekunden bestanden. Die PostgreSQL-Testdatenbank wurde angelegt und entfernt. |
| Systemcheck und Migrationsprüfung | Systemcheck im Testlauf ohne Befund. Keine offenen Modelländerungen. |
| Coverage | 1032 von 1042 Anweisungen und 151 von 158 Zweigen ausgeführt. Die Konsole zeigt 99 % kombiniert. Die neuen Video-API-Module erreichen 100 %. |
| Ruff | Lint bestanden, 89 Dateien bereits korrekt formatiert. |

Die Wiedergabe im Kursfrontend folgt mit den HLS-Endpunkten in P07c.

## 14.12.2026 · P07b, Redis-Cache der Videoliste

Der Komponentenlauf setzt auf 5b4894c auf und verwendet Python 3.12.16 auf
Alpine, Django 5.2.20, PostgreSQL 19.0 und Redis 8.12.1.

| Prüfung | Ergebnis |
| --- | --- |
| TDD-Rotphase | Die neue Testdatei scheitert zunächst am fehlenden Cache-Modul. Die 156 vorhandenen Tests bestehen. |
| Cache-Treffer und TTL | Redis speichert auch die leere Liste. Auf einen Treffer folgt keine Katalogabfrage. Das TTL liegt bei 900 Sekunden. |
| URL und Zugriff | Redis speichert den relativen Thumbnail-Pfad. Zwei Anfragen mit verschiedenen Hosts und Schemata erhalten passende URLs. Authentifizierung läuft vor dem Cache-Zugriff. |
| Invalidierung | Erstellen, Ändern, Löschen, Kategorie-Umbenennung und Übergang auf Ready sind nach Commit sichtbar. Rollback erhält den alten Cache und legt unbestätigte Daten nicht in Redis ab. |
| Gleichzeitige Befüllung | Eine Abfrage, die beim Generationswechsel schon läuft, kann den neuen Cache-Eintrag nicht mit alten Daten überschreiben. |
| Redis-Fehler | Simulierte Lese- und Schreibfehler lassen die API auf PostgreSQL zurückfallen. Ein Fehler bei der Invalidierung wird protokolliert, die Änderung bleibt gespeichert. |
| Django-Tests | 165 Tests in 24,849 Sekunden bestanden. |
| Coverage | 1086 von 1096 Anweisungen und 157 von 164 Zweigen ausgeführt. Die Konsole zeigt 99 % kombiniert. |
| Checks | Systemcheck, Migrationsprüfung und Ruff bestanden. |
| Patch | Auf LF- und CRLF-Arbeitskopien von 5b4894c geprüft. |

Im Windows-Docker-Setup bestanden 165 Tests in 18,234 Sekunden bei 99 %
Coverage. Die Migrationsprüfung und Ruff bestanden ebenfalls.

## 15.12.2026 · P07c, geschützte HLS-Auslieferung

Der Komponentenlauf verwendet Python 3.12.16 auf Alpine, Django 5.2.20,
PostgreSQL 19.0 und Redis 8.12.1.

| Prüfung | Ergebnis |
| --- | --- |
| TDD-Rotphase | Die neuen Tests für Authentifizierung und Wiedergabe scheiterten zunächst an den fehlenden Routen. |
| Zugriff | Fehlende oder ungültige Access-Cookies ergeben 401. Fehlende Dateien, andere Auflösungen, unfertige Videos und Symlinks ergeben 404. |
| HLS-Vertrag | Playlists liefern relative Segment-URLs mit abschließendem Slash. Die Segmente werden gestreamt. Content-Type, CORS und Cache-Header stimmen. |
| FFmpeg-Ausgabe | Ein synthetischer Testclip lieferte pro Auflösung eine Playlist und drei Segmente über die Django-API. FFprobe bestätigte die Zielhöhe und AAC im jeweils ersten ausgelieferten Segment. |
| Django-Tests | 171 Tests in 29,888 Sekunden bestanden. |
| Coverage | 99 % kombiniert bei einem Mindestwert von 95 %. |
| Checks | Systemcheck, Migrationsprüfung, Ruff und Formatierung bestanden. |

Im Windows-Docker-Setup bestanden 171 Tests in 18,708 Sekunden bei 99 %
Coverage. Der Django-Systemcheck meldete keine Probleme. Es stehen keine
Migrationen aus. Ruff meldete keine Verstöße und 93 korrekt formatierte
Dateien. Die Wiedergabe im Kursfrontend ist im folgenden Integrationslauf dokumentiert.

## 15.12.2026 · P08a, Admin-Upload und Wiedergabe im Kursfrontend

Der Lauf verwendet die unveränderte Kursfrontend-Revision `eec23e0`,
Chrome for Testing 151 im Headless-Modus, HLS.js 1.6.7, Nginx, Gunicorn,
PostgreSQL 19.0, Redis 8.12.1 und RQ 3.0.1. Die Komponenten liefen isoliert
unter Linux. Für HLS.js verwendete der Browser eine lokale Kopie der vom
Kursfrontend referenzierten CDN-Datei.

| Prüfung | Ergebnis |
| --- | --- |
| Admin-Upload und Verarbeitung | Der Upload eines synthetischen 1080p-Clips ging per HTTP über Nginx an Django. Der Redis-Auftrag wurde vom RQ-Worker mit FFmpeg verarbeitet. Das Video wechselte von Pending auf Ready. |
| Dashboard | Der Browser meldete den Zuschauer über das Kursformular an. Beide Cookies waren HttpOnly. Das Dashboard zeigte Titel, Kategorie und geladenes JPEG-Thumbnail. |
| Auflösungen | Das Kursfrontend lud in 480p, 720p und 1080p die jeweilige Playlist und Segmente mit HTTP 200. Der Browser dekodierte und spielte jeweils in der gewählten Höhe. |
| Wiedergabesteuerung | Pause und Fortsetzen funktionierten. Nach dem Setzen der Wiedergabeposition auf Sekunde 8 lief das Video weiter. Die native Vollbildschaltfläche öffnete das Video im Vollbild. |
| Zugriff | Ohne Anmeldung ergaben Playlist und Segment HTTP 401. Das Originalvideo war unter `/media/videos/1/original.mp4` nicht abrufbar. Nach Logout waren beide Auth-Cookies gelöscht und die Playlist ergab wieder HTTP 401. |

## 15.12.2026 · P08b, SMTP und Sitzungen nach Passwortwechsel

Der isolierte Linux-Lauf verwendete das unveränderte Kursfrontend `eec23e0`,
Headless Chrome, PostgreSQL, Redis, einen echten RQ-Worker und einen lokalen
SMTP-Empfänger mit STARTTLS und einem nur für den Test vertrauten Zertifikat.

| Prüfung | Ergebnis |
| --- | --- |
| SMTP und Links | Der Worker übertrug Aktivierungs- und Reset-Mail per STARTTLS. Beide Links öffneten das Kursfrontend. Aktivierung, Passwortwechsel und anschließender Login waren erfolgreich. |
| Maildarstellung | HTML- und Textteil enthielten identische Links. Das eingebettete Logo war vorhanden. Headless Chrome zeigte die HTML-Mails bei 360 und 1280 Pixeln ohne horizontalen Überlauf. |
| Bestehende API-Sitzung | Nach erfolgreichem Passwortwechsel lieferte die Videoliste mit dem bisherigen Access-Cookie HTTP 401. Der bisherige Refresh-Cookie ergab ebenfalls HTTP 401. Der neue Login war erfolgreich. |
| Django-Tests | 172 Tests in 43,208 Sekunden bestanden. Kombinierte Coverage 99 % bei einem Mindestwert von 95 %. |
| Checks | Systemcheck, Migrationsprüfung, Ruff und Formatierung bestanden. Die vier Hinweise aus `check --deploy` sind in der [Sicherheitsdokumentation](security.md#p08b--sitzungen-und-lokale-abgabe) erläutert. |

P04c dokumentiert die Zustellung über IONOS auf Windows. P08b wiederholte den
Versand mit einem lokalen Empfänger. IONOS führt Port 587 mit STARTTLS als
Alternative zu Port 465 mit direktem TLS.
[IONOS TLS-Serverdaten](https://www.ionos.com/help/email/ssl-encryption-for-email/updating-your-email-settings-to-tls-12-for-imap-pop3-and-smtp/)

Im Windows-Docker-Setup bestanden 172 Tests in 18,757 Sekunden bei 99 %
Coverage. Der Django-Systemcheck meldete keine Probleme. Es stehen keine
Migrationen aus. Ruff meldete keine Verstöße und 93 korrekt formatierte Dateien.

## 16.12.2026 · P09a, frischer Quellstand und Abgabeprüfung

Der Lauf begann mit dem GitHub-Quellarchiv von `51d3103`, der Verschiebung
der Thumbnail-Hilfsfunktion und einer neu aus `.env.example` erzeugten `.env`.
PostgreSQL 19.0 und Redis 8.12.1 starteten mit leeren Datenverzeichnissen.
Das Backend lief mit Python 3.12.16 auf Alpine und FFmpeg 8.1.4.

| Prüfung | Ergebnis |
| --- | --- |
| Start und Neustart | Der originale Entrypoint sammelte statische Dateien, führte die Migrationen aus und erzeugte den Admin. Admin-Login und statische Dateien funktionierten über Nginx. Nach Neustart von PostgreSQL und Backend wurde der vorhandene Admin erkannt. |
| Redis und RQ | Der Cache lag mit der vorgesehenen TTL in Redis DB 1. Ein echter RQ-Worker verarbeitete den Testauftrag aus DB 0. |
| Dateien und Compose | Nginx lieferte die öffentliche Testdatei aus. Private Pfade und `.env` blieben außerhalb des öffentlichen Zugriffs. Die sieben Kursdateien waren bytegleich mit `d7d4850`, der Entrypoint hatte Ausführungsrechte. Compose 2.40.3 validierte die Konfiguration. |
| Abgabestand | Im frischen GitHub-Archiv waren keine `.env`, Laufzeitmedien oder Kopie des Kursfrontends enthalten. Die beigefügte Lernlizenz entspricht der Datei aus dem Kursfrontend. |
| Qualität | 172 Tests bestanden. 1145 von 1157 Anweisungen und 171 von 178 Zweigen wurden ausgeführt. Kombinierte Coverage 99 %. Systemcheck, Migrationsprüfung, Ruff und Formatierung bestanden. |
| Clean Code | 123 Produktionsfunktionen und -methoden per AST geprüft. Höchstens 14 Zeilen pro Funktionskörper ohne Docstrings. Tests und Migrationen lagen außerhalb dieser Prüfung. |
| Kursfrontend | Login-, Registrierungs- und Reset-Anfrageformulare bei 390 und 1280 Pixeln ohne horizontalen Überlauf angezeigt. Der Registrierungsbutton blieb bei leeren Feldern aktiv, die Formularprüfung blockierte das Absenden. |

Der Docker-Daemon konnte in der Linux-Testumgebung seinen Socket nicht öffnen.
Der ergänzende Docker-Desktop-Lauf ist unter P09b dokumentiert.

## 19.12.2026 · P09b, Windows-Docker-Neubau

Der Abgabetest mit Docker Desktop unter Windows wurde für einen frischen
lokalen Checkout von `c57d2ae` bestätigt. Der bestätigte Ablauf umfasst den
Build ohne Build-Cache, den Start einer eigenen Compose-Instanz mit neuer
`.env` und den Admin-Login mit den für diesen Lauf gesetzten Zugangsdaten.
Die Schritte stehen in der [Demo-Anleitung](../DEMO_FLOW.md#first-start-from-a-clean-checkout).
