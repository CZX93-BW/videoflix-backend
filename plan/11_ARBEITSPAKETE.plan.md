# Arbeitspakete

[Planungsübersicht](00_START.plan.md)

## Reihenfolge und Aufwand

Die Planung ist ein Richtwert und keine Zusage. Sie berücksichtigt sieben Stunden täglich, den angebrochenen 07.12. und einen Puffer bis Heiligabend. Tests und Dokumentation gehören zu jedem Paket.

| Paket | Inhalt | Abhängigkeit | Zielzeitraum | Richtwert |
| --- | --- | --- | --- | --- |
| P00 | Spezifikationen prüfen und offene Startfragen lösen | – | 07.–08.12. | 5 h |
| P01 | Docker-Grundgerüst, Settings, Custom User Model samt erster Migration, PostgreSQL/Redis, Test- und Ruff-Konfiguration | P00 | 08.–09.12. | 8 h |
| P02 | Registrierung, Aktivierung und Aktivierungsmail mit RQ | P01 | 09.–10.12. | 9 h |
| P03 | Cookie-Login, Refresh, Logout, Origin-Schutz | P02 | 10.–11.12. | 9 h |
| P04 | Passwort-Reset, Reset-Mail, gemeinsame Mail-Logik vervollständigen, IONOS-Test | P02–03 | 12.–13.12. | 10 h |
| P05 | Category/Video, Admin, Upload-Validierung und Dateispeicher | P01 | 14.12. | 7 h |
| P06 | Job-Lifecycle, FFmpeg, HLS, Thumbnails, Fehler und Cleanup | P05 | 15.–16.12. | 13 h |
| P07 | Videoliste, Cache, Playlist/Segment, geschützter Dateizugriff | P03, P06 | 17.–18.12. | 10 h |
| P08 | Echte Worker-, Browser- und SMTP-Integration, Sicherheitsreview | P04, P07 | 19.–20.12. | 10 h |
| P09 | Dokumentation, Clean-Start-Test, DoD-Abgleich und Abnahmeprüfung | P08 | 20.–21.12. | 9 h |

Gesamtrichtwert: 90 Stunden. Die Zeitfenster können sich innerhalb eines Tages überschneiden; Abhängigkeiten bleiben maßgeblich. Bis 24.12. verbleibt Puffer für tatsächliche Laufzeitprobleme, Fehlerkorrekturen und Nachprüfung. Die offizielle Frist am 05.01.2027 bleibt der externe Sicherheitsrahmen. Bei früherer Fertigstellung keine zusätzlichen Features ohne Anforderung.

## Teilpakete für P01

| Paket | Inhalt | Abhängigkeit |
| --- | --- | --- |
| P01a | Freigegebene Planung, Entwicklungsnotizen und erste README | Projektordner, Git und GitHub eingerichtet |
| P01b | Django-Projekt, Settings, Custom User Model, Admin, Initialmigration, Python-Abhängigkeiten sowie Test- und Ruff-Konfiguration | P01a |
| P01c | Docker-Kursdateien, PostgreSQL, Redis, Startprüfung und dokumentierte Integrationsergebnisse | P01b |

Die drei Teilpakete decken zusammen den ursprünglichen Umfang von P01 ab. Nach jedem
Teilpaket werden die Änderungen lokal geprüft und der tatsächliche Stand dokumentiert.
Der erste reguläre Dockerstart erfolgt nach Übernahme des eigenen Benutzermodells
und seiner Initialmigration.

## Teilpakete für P02

| Paket | Inhalt | Abhängigkeit |
| --- | --- | --- |
| P02a | Aktivierungstoken, GET-Aktivierung, Ablauf und einmalige Verwendung einschließlich paralleler Requests | P01 |
| P02b | Aktivierungsmail als HTML/Text, Frontend-Link und RQ-Versand | P02a |
| P02c | Registrierung, Validierung, inaktiver Account, Origin-Prüfung und Mailjob nach Commit | P02a–b |

Die Reihenfolge schafft zuerst einen nutzbaren Aktivierungsendpunkt und danach
den Versand. Die Registrierung führt beide Teile zusammen. Die Origin-Prüfung
beginnt mit dem öffentlichen POST in P02c und wird in P03 für die weiteren
Authentifizierungsendpunkte verwendet.

## Teilpakete für P03

| Paket | Inhalt | Abhängigkeit |
| --- | --- | --- |
| P03a | E-Mail-Login, Tokenpaar als HttpOnly-Cookies und Origin-Schutz | P02 |
| P03b | Refresh aus dem Cookie und Prüfung von Access-Cookies für geschützte API-Endpunkte | P03a |
| P03c | Logout, Refresh-Blacklist und Löschen der Cookies | P03b |

## Teilpakete für P04

| Paket | Inhalt | Abhängigkeit |
| --- | --- | --- |
| P04a | Einmaliger Passwortwechsel mit Reset-Link und Origin-Prüfung | P03 |
| P04b | Anforderung eines Reset-Links, Reset-Mail und Versand über RQ | P04a, P02b |
| P04c | Lokale Mail-Integration mit Kursfrontend und IONOS-Test | P04b |

## Teilpakete für P05

| Paket | Inhalt | Abhängigkeit |
| --- | --- | --- |
| P05a | Kategorien, Videometadaten, Status und Initialmigration | P01 |
| P05b | Dateifelder, Speicherpfade und Upload-Validierung mit FFprobe | P05a |
| P05c | Kategorien und Video-Upload im Django Admin | P05b |

## Teilpakete für P06

| Paket | Inhalt | Abhängigkeit |
| --- | --- | --- |
| P06a | FFmpeg-Konvertierung, HLS-Prüfung und Thumbnail im privaten Arbeitsverzeichnis | P05c |
| P06b | RQ-Anbindung, Statusübergänge und Veröffentlichung der fertigen Dateien | P06a |
| P06c | Wiederholung im Admin und Bereinigung beim Löschen | P06b |

## Teilpakete für P07

| Paket | Inhalt | Abhängigkeit |
| --- | --- | --- |
| P07a | Authentifizierte Videoliste für das Kursfrontend | P03, P06 |
| P07b | Redis-Cache für Videometadaten und Invalidierung | P07a |
| P07c | Geschützte HLS-Playlists und Segmente | P07a, P06 |

## Teilpakete für P08

| Paket | Inhalt | Stand |
| --- | --- | --- |
| P08a | Admin-Upload, echte RQ-Verarbeitung und Wiedergabe im Kursfrontend | Unter Linux geprüft |
| P08b | SMTP- und Link-Flows abgleichen, Sicherheitsreview abschließen | STARTTLS und Browser unter Linux geprüft. Tests, Migrationsprüfung und Ruff auch unter Windows bestanden. |

## Teilpakete für P09

| Paket | Inhalt | Stand |
| --- | --- | --- |
| P09a | Frischer Quellstand, Abgleich mit der Kurscheckliste und Abgabedokumentation | Linux-Komponentenlauf und Compose-Konfiguration geprüft |
| P09b | Docker-Neubau aus frischem Checkout und abschließender Testnachweis | Docker Desktop unter Windows mit `c57d2ae` bestätigt |

## Stand am 14.12.2026

P01a und P01b wurden lokal übernommen, versioniert und auf GitHub übertragen.
P01c wurde lokal übernommen und unter Windows mit Docker Desktop geprüft.
Build, Start, Admin-Login und Neuerstellen der Container sind erfolgreich.
Der Admin-Account bleibt erhalten. 19 Tests, Systemcheck, Migrationsprüfung
und Ruff sind bestanden. P01 ist damit umgesetzt und lokal geprüft.
P01c ist in drei Commits bis einschließlich 515d8ac auf GitHub übertragen.
P02a wurde lokal übernommen. Alle 31 Tests gegen PostgreSQL sind im
Windows-Docker-Setup bestanden. Systemcheck, Migrationsprüfung und Ruff sind
sauber. P02a ist bis 7e9f573 auf GitHub übertragen. P02b wurde lokal übernommen
und unter Windows mit Docker Desktop geprüft. Alle 48 Tests, der Systemcheck,
die Migrationsprüfung und Ruff sind bestanden. P02b ist bis 15dcb9a auf GitHub.
P02c verbindet Registrierung und Aktivierungsmail. Alle 58 Tests sowie
Systemcheck, Migrationsprüfung und Ruff sind im Windows-Docker-Setup bestanden.
P02c ist bis bb4cc14 auf GitHub. P03a ergänzt den Login. Alle 65 Tests sowie
Systemcheck, Migrationsprüfung und Ruff sind im Windows-Docker-Setup bestanden.
P03a ist bis 178cb29 auf GitHub. P03b ergänzt den Token-Refresh und die
Prüfung des Access-Cookies. Alle 73 Tests sowie Systemcheck, Migrationsprüfung
und Ruff sind im Windows-Docker-Setup bestanden. P03b ist bis 97ea01b auf
GitHub. P03c ergänzt Logout und Refresh-Blacklist. Alle 79 Tests sowie
Systemcheck, Migrationsprüfung und Ruff sind im Windows-Docker-Setup bestanden.
P03c ist bis 9fa2024 auf GitHub. P04a ergänzt die Passwortbestätigung.
Alle 88 Tests, Systemcheck, Migrationsprüfung und Ruff sind im
Windows-Docker-Setup bestanden. P04a ist bis 287e1ab auf GitHub. P04b ergänzt
die Reset-Anfrage und den Mailjob. Alle 96 Tests sowie Systemcheck,
Migrationsprüfung und Ruff sind im Windows-Docker-Setup bestanden. P04b ist
bis edea941 auf GitHub. In P04c wurden Aktivierung, Login, Passwort-Reset und
die IONOS-Zustellung lokal geprüft. P04c ist bis b78e5cf auf GitHub.
P05a legt Kategorien und Videometadaten an. Migration, 101 Tests,
Migrationsprüfung und Ruff sind im Windows-Docker-Setup bestanden. P05a ist bis
692941c auf GitHub. P05b ergänzt Dateifelder und FFprobe-Prüfung. Migration,
113 Tests, Migrationsprüfung und Ruff sind im Windows-Docker-Setup bestanden.
P05b ist bis 5bf5a39 auf GitHub. P05c verbindet die Prüfung mit dem Admin-Upload
und lässt neue Videos auf Pending. Der Browsertest, 121 Tests, Migrationsprüfung
und Ruff sind im Windows-Docker-Setup bestanden. P05c ist bis 3a4cc8b auf GitHub.
P06a erzeugt die HLS-Varianten und das Thumbnail. Die lokale Konvertierung,
130 Tests, Migrationsprüfung und Ruff sind im Windows-Docker-Setup bestanden.
P06a ist bis a17d8ed auf GitHub. P06b reiht neue Uploads nach Commit ein und
veröffentlicht die Dateien vor dem Status Ready. Das vorhandene Testvideo
erreichte lokal Ready. Migration, 141 Tests, Migrationsprüfung und Ruff sind
im Windows-Docker-Setup bestanden. P06b ist bis 6497e06 auf GitHub. P06c
ergänzt die Wiederholung im Admin und die Dateibereinigung über RQ. Beide
Abläufe, 149 Tests, Migrationsprüfung und Ruff sind im Windows-Docker-Setup
bestanden. P06c ist bis 3bce417 auf GitHub. P07a stellt fertige Videos über
`GET /api/video/` bereit. Der Browsertest, 156 Tests, Migrationsprüfung und
Ruff sind im Windows-Docker-Setup bestanden. P07a ist bis 5b4894c auf GitHub.
P07b ergänzt den Redis-Cache und die Invalidierung nach Commit. Im Windows-Docker-Setup
bestanden 165 Tests bei 99 % Coverage. P07c liefert die HLS-Playlists und Segmente
über die geschützte Video-API aus. P08a bestätigte die Wiedergabe in allen drei
Auflösungen mit dem unveränderten Kursfrontend.

## Startreihenfolge

P01 enthält das Custom User Model, den kompatiblen Manager und AUTH_USER_MODEL vor der ersten Migration bzw. dem ersten regulären Containerstart. Das Entrypoint-Skript führt Migrationen und Superuser-Erstellung automatisch aus. P02 setzt auf diesem Modell auf und enthält bereits die Aktivierungsmail samt Queue-Anbindung und Tests; P04 ergänzt den Reset-Flow.

## Paketabschluss

Akzeptanzkriterien des Pakets prüfen, Tests und Linting ausführen, relevante Planänderungen begründen. Fortschritt, Befunde und konkrete Lösungen dokumentieren. Keine noch nicht überprüfte Funktion als erledigt kennzeichnen. Jeder weitere Schritt baut auf dem freigegebenen Verhalten des vorherigen Pakets auf.
