# Videoflix – Projektverlauf

[Planungsübersicht](plan/00_START.plan.md)

## 07.12.2026 – Projektstart und Planung

Die Checkliste und die zehn API-Endpunkte bilden die Grundlage. Das offizielle Frontend wurde hinsichtlich Authentifizierung, E-Mail-Links, HLS-Player und Videometadaten geprüft. Die Docker-Vorlage stellt Python 3.12, FFmpeg, Gunicorn, PostgreSQL, Redis und Nginx bereit; der RQ-Worker startet im Backend-Container.

Die acht Interviewblöcke sind abgestimmt. Die Spezifikationen sind freigegeben. Technische Vertragslücken und Risiken sind separat erfasst. Bei der Gegenprüfung wurde die erste User-Migration P01 zugeordnet, damit das Entrypoint-Skript von Beginn an mit dem richtigen Modell arbeitet. Die Aktivierungsmail wurde P02 zugeordnet. Private Daten im Docker-Build-Kontext bleiben ein eigener Prüfpunkt. Die lokale Implementierung beginnt mit den Teilpaketen von P01.

## 07.12.2026 – Lokales Repository und GitHub

Der Projektordner wurde angelegt und Git auf main initialisiert. Die .gitignore ist
versioniert. Das öffentliche Repository ist als origin verbunden, main verfolgt
origin/main. Der lokale Stand und GitHub sind synchronisiert.

[Backend-Repository](https://github.com/CZX93-BW/videoflix-backend)

## 07.12.2026 – P01a, Projektbasis und Planung

Das erste Teilpaket übernimmt die freigegebenen Spezifikationen und die
Entwicklungsnotizen. Die README beschreibt den aktuellen Stand. P01b enthält
Django und das Benutzermodell, P01c ergänzt Docker und die Dienste.
P01a wurde lokal übernommen und versioniert.

## 07.12.2026 – P01b, Django und Benutzermodell

Das Django-Projekt und die Auth-App sind vorbereitet. Das eigene User Model ist
Teil der Initialmigration. Der Manager normalisiert E-Mail-Adressen und unterstützt
die Superuser-Erstellung der Kursvorlage. Django Admin verwendet den Benutzernamen.
PostgreSQL erzwingt die Eindeutigkeit der E-Mail-Adresse.

Die 19 Komponententests sind bestanden. Die Zeilenabdeckung liegt bei 100 %,
die Zweigabdeckung bei 91,7 %. Der [Testbericht](docs/development/test_results.md)
enthält die ausgeführten Prüfungen. P01b wurde lokal übernommen und auf GitHub
übertragen. Der vollständige Dockerstart folgt in P01c.

## 08.12.2026 – P01c, Docker-Setup

Die sieben Dateien aus dem Docker-Material wurden in der dokumentierten Revision
übernommen. Die README beschreibt Konfiguration und Start unter Windows, Linux
und macOS. Der Entrypoint erhält das Ausführungsrecht für den Bind-Mount.

Die Komponentenprüfungen haben Superuser-Erstellung, Admin-Login, Staticfiles,
Redis-Cache und einen echten RQ-Job abgedeckt. Das Paket wurde lokal übernommen
und die .env eingerichtet. Der erste Startversuch scheiterte an der noch nicht
erreichbaren Docker-Engine. Nach deren Start waren Build, Migrationen,
Staticfiles und Admin-Login unter Windows erfolgreich.

Die lokale Testausführung umfasst 19 bestandene Tests, 100 % Zeilenabdeckung
und 91,7 % Zweigabdeckung. Systemcheck, Migrationsprüfung und Ruff sind bestanden.
Nach down und up ohne Volume-Löschung erkennt der Entrypoint den bestehenden
Admin-Account. Der erneute Login mit denselben Zugangsdaten funktioniert.
Gunicorn und RQ starten ebenfalls erneut. P01 ist umgesetzt und lokal geprüft.

## 10.12.2026 – P02a, Kontoaktivierung

P01c wurde in drei Commits bis 515d8ac auf GitHub übertragen. P02 ist in
Kontoaktivierung, Aktivierungsmail und Registrierung aufgeteilt.

Der Aktivierungsendpunkt prüft den signierten Link, seine Gültigkeit von
24 Stunden und den inaktiven Account. Prüfung und Zustandswechsel liegen in
einer Transaktion mit Zeilensperre. Zwei parallele Requests können den Account
dadurch nur einmal aktivieren. Die Tests bestätigen außerdem allgemeine Fehler,
unveränderte Passwörter und Berechtigungen sowie ausbleibende Login-Cookies.

Nach der Rotphase mit fehlendem Endpunkt bestehen alle 31 Tests gegen PostgreSQL.
Die Zeilenabdeckung beträgt 100 %. Systemcheck, Migrationsprüfung und Ruff sind
bestanden. P02a wurde anschließend lokal übernommen. Im Windows-Docker-Setup
bestehen alle 31 Tests in 2,424 Sekunden. Die Zeilenabdeckung bleibt bei 100 %,
die Zweigabdeckung bei 92,9 %. Systemcheck, Migrationsprüfung und Ruff sind
ebenfalls sauber. Mailversand und Registrierung folgen in den nächsten Teilpaketen.

## 11.12.2026 – P02b, Aktivierungsmail

Ausgangspunkt ist GitHub-Revision 7e9f573 mit abgeschlossener Kontoaktivierung.
Die Mailtests wurden vor dem Versandcode angelegt; der erste Lauf scheitert am
fehlenden Mailmodul. Danach wurden HTML/Text-Templates, das eingebettete Kurslogo,
Frontend-Link und RQ-Job ergänzt. Die Kurslizenz liegt mit Quellenhinweis bei.

Der Job prüft den Account und den ursprünglichen Token unmittelbar vor Versand.
Temporäre SMTP-Fehler werden höchstens dreimal wiederholt, permanente Fehler
beenden den Job. Enqueue läuft über den bestehenden Commit-Modus. Die Tests
umfassen außerdem echte Redis-Jobs und forkende RQ-Worker. Ergebnisse stehen im
Testprotokoll. Die lokale Prüfung unter Windows mit Docker Desktop bestätigt
48 bestandene Tests in 5,390 Sekunden. Systemcheck, Migrationsprüfung und Ruff
sind sauber. Die Registrierung folgt in P02c. Der Versand über IONOS wird in
P04 geprüft.

## 11.12.2026 – P02c, Registrierung

P02b ist mit Code und lokalem Testnachweis bis 15dcb9a auf GitHub übertragen.
P02c ergänzt `POST /api/register/`. E-Mail und Passwort werden geprüft.
PostgreSQL erzwingt eindeutige E-Mail-Adressen. Der neue Account bleibt bis zur
Aktivierung inaktiv. Queue und 201-Antwort erhalten denselben Token.

Der exakte Origin wird vor der Registrierung geprüft. Wenn Redis nach dem
Commit ausfällt, meldet der Endpunkt 503 und protokolliert die Konto-ID für den
erneuten Versand durch den Admin. Die Queue-Prüfung und der Link bis zur
Aktivierung sind im Testprotokoll belegt. Unter Windows mit Docker Desktop
bestehen alle 58 Tests in 7,261 Sekunden. Systemcheck, Migrationsprüfung und
Ruff sind sauber. Der Browserlauf mit dem Kursfrontend steht noch aus.

## 11.12.2026 – P03a, Login

P02c ist mit lokalem Testnachweis bis bb4cc14 auf GitHub. P03a ergänzt
`POST /api/login/`. E-Mail und Passwort werden geprüft, danach erhält ein aktives
Konto das Tokenpaar als HttpOnly-Cookies. Der JSON-Response enthält die
dokumentierten Kontodaten. Der Origin-Schutz wird aus der Registrierung übernommen.

Die automatisierten Tests prüfen den Login, beide Cookie-Laufzeiten und die
einheitlichen Fehlerantworten. Unter Windows mit Docker Desktop bestehen
alle 65 Tests in 8,798 Sekunden. Systemcheck, Migrationsprüfung und Ruff sind
sauber. Refresh,
Access-Cookie-Prüfung und Logout werden in eigenen Teilpaketen umgesetzt.

## 11.12.2026 – P03b, Token-Refresh und Access-Cookie

P03a ist mit lokalem Testnachweis bis 178cb29 auf GitHub. P03b ergänzt den
Refresh-POST mit Origin-Prüfung. Bei gültigem Refresh wird nur der Access-Cookie
erneuert. Inaktive und gelöschte Konten sowie gesperrte Tokens werden
abgelehnt. Geschützte DRF-Views verwenden den Access-Cookie. Der
Integrationstest reicht vom Login über einen abgelaufenen Access-Cookie
bis zum erfolgreichen Zugriff nach dem Refresh. Unter Windows mit Docker
Desktop bestehen alle 73 Tests in 9,432 Sekunden. Systemcheck, Migrationsprüfung
und Ruff sind sauber. Der Logout folgt in P03c.

## 12.12.2026 – P03c, Logout

P03b ist mit lokalem Testnachweis bis 97ea01b auf GitHub. P03c ergänzt den
Logout mit Origin-Prüfung und übernimmt die Cookie-Attribute aus dem Login.
Bei Erfolg wird der Refresh serverseitig gesperrt. Beide Cookies laufen auch
bei einem fehlenden oder ungültigen Refresh ab. Der Integrationstest prüft
den Ablauf von der Anmeldung bis zur Ablehnung des gesperrten Refresh-Tokens.
Unter Windows mit Docker Desktop bestehen alle 79 Tests in 10,115 Sekunden.
Systemcheck, Migrationsprüfung und Ruff sind sauber. Der Browsertest steht
noch aus. P04 ergänzt den Passwort-Reset.

## 12.12.2026 – P04a, Passwortbestätigung

P03c ist mit lokalem Testnachweis bis 9fa2024 auf GitHub. P04a ergänzt die
Passwortbestätigung mit einem eine Stunde gültigen Django-Token. Die
Zeilensperre verhindert den doppelten Passwortwechsel bei parallelen
Anfragen. Der Endpunkt nutzt die vorhandene Origin-Prüfung und prüft das
neue Passwort gegen die Django-Validatoren. Unter Windows mit Docker Desktop
bestehen alle 88 Tests in 10,558 Sekunden. Systemcheck, Migrationsprüfung und
Ruff sind sauber. Anforderung und Versand der Reset-Mail folgen in P04b.

## 12.12.2026 – P04b, Reset-Anfrage und Reset-Mail

P04a ist mit lokalem Testnachweis bis 287e1ab auf GitHub. P04b ergänzt die
Reset-Anfrage und die HTML- und Text-Mail. Die öffentliche Antwort bleibt
gleich, wenn ein Konto fehlt oder Redis den Job nicht annimmt. Der Worker
prüft den ursprünglichen Token vor der Zustellung. Der Integrationstest
folgt einer in Redis gespeicherten Testaufgabe bis zum Passwortwechsel.
Unter Windows mit Docker Desktop bestehen alle 96 Tests in 11,197 Sekunden.
Systemcheck, Migrationsprüfung und Ruff sind sauber. Der Versand an ein echtes
IONOS-Postfach und der Browserlauf folgen in P04c.

## 14.12.2026 – P04c, Mail-Integration

P04b ist bis edea941 auf GitHub. Im Kursfrontend funktionierten die
Aktivierung und der Passwortwechsel mit Console-Mail. Der Login akzeptierte
anschließend das neue Passwort. IONOS lehnte den ersten SMTP-Versuch mit 535
ab, da der Benutzername noch ein Platzhalter war. Nach der Korrektur in der
lokalen Konfiguration kam die Testmail an. Aktivierung und Login mit dem
IONOS-Testkonto sowie der Login nach dem Reset waren erfolgreich. Die
Maildarstellung auf schmalen Geräten bleibt für die Abnahme offen.

## 14.12.2026 – P05a, Videodatenmodell

P04c ist bis b78e5cf auf GitHub. P05a legt die erste Migration für Kategorien
und Videometadaten an. Die Tests prüfen die Statuswerte, den Schutz belegter
Kategorien und die Sortierung bei gleichem Erstellungsdatum. Unter Windows
mit Docker Desktop wurde die Migration angewendet. Alle 101 Tests bestanden
in 11,497 Sekunden. Die Migrationsprüfung und Ruff sind sauber. Dateifelder
und Upload-Validierung folgen in P05b. Der Admin-Upload folgt in P05c.

## 14.12.2026 – P05b, Videodateien

P05a ist bis 692941c auf GitHub. P05b legt private Pfade für die Quelle und
öffentliche Pfade für das Vorschaubild fest. Die FFprobe-Prüfung berücksichtigt
Rotation und begrenzt MP4-Quellen auf 250 MiB und fünf Minuten. Migration und
113 Tests bestehen im Komponentenlauf. Synthetische Videos bestätigen die
Prüfung mit FFprobe. Lokal unter Windows wurde die Migration angewendet.
113 Tests bestanden in 11,489 Sekunden. Migrationsprüfung und Ruff sind
sauber. P05c bindet die Prüfung an den Django Admin.

## 14.12.2026 – P05c, Video-Upload im Admin

P05b ist bis 5bf5a39 auf GitHub. Im Admin lassen sich Kategorien anlegen und
MP4-Quellen mit Metadaten speichern. FFprobe prüft die Datei im Formular.
Erfolgreiche Uploads legen die Quelle im privaten Speicher ab und belassen das
Video auf Pending. Der lokale Browsertest bestätigt die Kategorie-Verwaltung,
den gültigen 1080p-Upload und die Ablehnung einer 720p-Datei. Unter Windows
bestanden 121 Tests in 13,243 Sekunden sowie Migrationsprüfung und Ruff. P06
ergänzt Konvertierung und Dateibereinigung.

## 14.12.2026 – P06a, HLS-Konvertierung

P05c ist bis 3a4cc8b auf GitHub. P06a erzeugt HLS in 480p, 720p und 1080p
sowie ein JPEG in einem frischen privaten Arbeitsverzeichnis. Synthetische
Dateien prüfen die Segmentgrenzen, die Ausrichtung und die optionale Tonspur.
FFmpeg-Fehler und unvollständige Ausgaben führen zur Bereinigung des
Arbeitsverzeichnisses. Lokal im Windows-Docker-Setup erzeugte das Testvideo
alle drei Varianten und das JPEG. Die 130 Tests bestanden in 13,361 Sekunden.
Migrationsprüfung und Ruff sind sauber. Die RQ-Anbindung folgt in P06b.

## 14.12.2026 – P06b, Videoverarbeitung über RQ

P06a ist bis a17d8ed auf GitHub. Neue Quellen landen nach Commit in der
`default`-Queue. Bereits vorhandene Pending-Quellen lassen sich durch
Speichern im Admin einreihen. Die UUID schützt Status und Ausgaben vor
überholten Aufträgen. Der Worker veröffentlicht die geprüften HLS-Dateien
und das JPEG vor dem Status Ready. Fehler beim Einreihen und Fehler in der
Verarbeitung werden als Failed sichtbar. Die originale MP4 bleibt für
die Wiederholung vorhanden. Nach der lokalen Migration und dem Neustart des
Backend-Containers erreichte das vorhandene Testvideo durch Speichern im
Admin den Status Ready. Alle 141 Tests bestanden in 14,649 Sekunden.
Migrationsprüfung und Ruff sind sauber. P06c ergänzt die Wiederholung im
Admin und die Bereinigung beim Löschen.

## 14.12.2026 – P06c, Wiederholung und Dateibereinigung

P06b ist bis 6497e06 auf GitHub. Admins können fehlgeschlagene Videos und
Pending-Videos ohne aktiven Auftrag mit neuer Kennung einreihen. Beim
einzelnen Löschen verhindert die Zeilensperre einen Konflikt mit dem
Verarbeitungsauftrag. Der Bereinigungsjob entfernt nach Commit Quelle,
HLS-Dateien und Thumbnail. Wenn Redis zu diesem Zeitpunkt nicht erreichbar
ist, erfolgt die Bereinigung lokal nach Commit. Im Windows-Docker-Setup
erreichte das separate Testvideo nach einem simulierten Failed-Status wieder
Ready. Nach dem Löschen waren sein privates Videoverzeichnis und sein
Thumbnail entfernt. Alle 149 Tests bestanden in 16,822 Sekunden.
Migrationsprüfung und Ruff sind sauber.

## 14.12.2026 – P07a, Videoliste

P06c ist bis 3bce417 auf GitHub. Die Video-API listet fertige Videos nach
Anmeldung. Ein Datenbankzugriff lädt die Videometadaten mit dem Namen der
Kategorie. Der Serializer gibt die absolute URL des öffentlichen Thumbnails
aus. Die Tests prüfen den Login, das Antwortformat, den Ready-Filter und die
Sortierung. Im Kursfrontend erschien das Testvideo mit Titel und Thumbnail
in der Kategorie Test. Lokal unter Windows bestanden 156 Tests in 17,312
Sekunden. Migrationsprüfung und Ruff sind sauber. Cache und Streaming folgen
in P07b und P07c.

## 14.12.2026 – P07b, Redis-Cache

P07a ist bis 5b4894c auf GitHub. Redis speichert die Metadaten fertiger Videos
für 900 Sekunden. Der Thumbnail-Host wird für jede Antwort separat ergänzt.
Nach einem Commit wechseln Änderungen an Videos oder Kategorien die Generation.
Die Tests prüfen den Cache-Treffer, den Rückfall auf PostgreSQL, Rollback und
eine Invalidierung während der Cache-Befüllung. Lokal unter Windows bestanden
165 Tests in 18,234 Sekunden bei 99 % Coverage. Migrationsprüfung und Ruff sind
sauber. Die lokalen Commits sind 6effa48 und a1f33b3.

## 15.12.2026 – P07c, geschützte HLS-Auslieferung

Die Video-API prüft den Access-Cookie für jede Playlist und jedes Segment.
Nur fertige Videos mit einer der drei vorgesehenen Auflösungen sind abrufbar.
Die Playlist-Ausgabe ergänzt den abschließenden Slash an den Segment-URLs,
sodass auch bereits konvertierte Videos mit dem Kursfrontend funktionieren.
Die API streamt die Segmente aus dem privaten Verzeichnis und schließt die
Datei nach dem Versand. Lokal unter Windows bestanden 171 Tests in 18,708
Sekunden bei 99 % Coverage. Migrationsprüfung und Ruff sind sauber. Die
Wiedergabe im Kursfrontend wurde in P08a geprüft.

## 15.12.2026 – P08a, Wiedergabeintegration

Die lokalen P07c-Commits sind a4dfca8 und eb4d1a3. Im isolierten Linux-Lauf
ging ein synthetischer MP4-Clip über Nginx in den Django Admin. Ein echter
RQ-Worker konvertierte ihn mit FFmpeg. Das unveränderte Kursfrontend zeigte
das Thumbnail und spielte 480p, 720p und 1080p im Browser ab. Pause,
Zeitsprung und Vollbild funktionierten. Der Logout löschte beide Cookies.
Danach antwortete der Playlist-Endpunkt mit HTTP 401.

## 15.12.2026 – P08b, SMTP-Abgleich und Sicherheitsreview

Der lokale P08a-Beleg steht in d2e17a3. Der Linux-Test nutzte einen lokalen
STARTTLS-Empfänger und einen echten RQ-Worker. Beide empfangenen Mail-Links
funktionierten im Kursfrontend. Der IONOS-Nachweis stammt aus P04c.
SimpleJWT prüft jetzt bei geschützten Anfragen und beim Refresh den aktuellen
Passwortstand. Nach einem Reset muss sich der Benutzer neu anmelden. Im
Windows-Docker-Setup bestanden 172 Tests in 18,757 Sekunden bei 99 % Coverage.
Migrationsprüfung und Ruff waren sauber.

## 16.12.2026 – P09a, Vorbereitung der Abgabe

Der frische Quellstand kam vom GitHub-Commit 51d3103. Der Entrypoint legte
den Admin mit neuer `.env` und leerer Datenbank an. Nach einem Neustart von
Backend und PostgreSQL war der Admin weiterhin vorhanden. Redis-Cache, RQ,
Nginx und die Testreihe wurden geprüft. Die Thumbnail-Hilfsfunktion liegt
jetzt in `video_app/api/functions.py`. Der Abgleich mit der Kurscheckliste und
die Demo-Anleitung sind im README verlinkt.

## 19.12.2026 – P09b, Windows-Docker-Neubau

Der frische lokale Checkout von `c57d2ae` ließ sich unter Windows mit Docker
Desktop neu bauen und starten. Der Login mit dem für diesen Lauf eingerichteten
Admin-Konto war erfolgreich. Damit ist der technische Abgabetest abgeschlossen.

## 19.12.2026 – Abschlussdokumentation

Die README und die technischen Fachseiten folgen dem Aufbau der bestehenden
Quizzly- und Coderr-Repositories. Die README verbindet Setup, Frontend, API
und Prüfbefehle mit dem [Dokumentationsindex](README.md#project-documentation).
Eigenständige Seiten erklären E-Mail, HLS und Hintergrundjobs. Die
[Testübersicht](docs/TESTING.md) unterscheidet automatisierte Tests,
Browserintegration und Docker-Abnahme. Der Gesamtcheck folgt danach.
