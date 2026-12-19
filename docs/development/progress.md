# Entwicklungsfortschritt

[Planungsübersicht](../../plan/00_START.plan.md)

| Datum | Paket | Stand |
| --- | --- | --- |
| 07.12.2026 | P00 | Checkliste, API-Vertrag und Interview ausgewertet. Frontend und Docker-Vorlage statisch geprüft. Spezifikationen freigegeben. |
| 07.12.2026 | Projektstart | Projektordner und Git eingerichtet. Die .gitignore wurde versioniert. main ist mit origin/main auf GitHub synchronisiert. |
| 07.12.2026 | P01a | Planung, Entwicklungsnotizen und erste README lokal übernommen und versioniert. |
| 07.12.2026 | P01b | Django-Grundgerüst, Benutzermodell, Admin und Initialmigration lokal übernommen, versioniert und auf GitHub übertragen. 19 Komponententests bestanden. |
| 08.12.2026 | P01c | Lokal übernommen. Docker-Build, Start, Admin-Login und Neuerstellen der Container unter Windows erfolgreich. Admin-Account bleibt erhalten. 19 Tests, Systemcheck, Migrationsprüfung und Ruff bestanden. |
| 10.12.2026 | P02a | Aktivierungstoken und Aktivierungsendpunkt lokal übernommen. 31 Tests im Windows-Docker-Setup bestanden, davon zwölf Aktivierungstests. Systemcheck, Migrationsprüfung und Ruff sauber. |
| 11.12.2026 | P02b | HTML/Text-Aktivierungsmail, eingebettetes Kurslogo und Versand über RQ umgesetzt. 48 Tests im Windows-Docker-Setup bestanden. Systemcheck, Migrationsprüfung und Ruff sauber. |
| 11.12.2026 | P02c | Registrierung, Origin-Prüfung und Aktivierungsjob verbunden. 58 Tests im Windows-Docker-Setup bestanden. Systemcheck, Migrationsprüfung und Ruff sauber. |
| 11.12.2026 | P03a | E-Mail-Login mit HttpOnly-Cookies umgesetzt und lokal im Windows-Docker-Setup geprüft. Alle 65 Tests, Systemcheck, Migrationsprüfung und Ruff bestanden. |
| 11.12.2026 | P03b | Token-Refresh und Prüfung des Access-Cookies umgesetzt und lokal im Windows-Docker-Setup geprüft. Alle 73 Tests, Systemcheck, Migrationsprüfung und Ruff bestanden. |
| 12.12.2026 | P03c | Logout, Refresh-Blacklist und Ablauf der Cookies lokal im Windows-Docker-Setup geprüft. Alle 79 Tests, Systemcheck, Migrationsprüfung und Ruff bestanden. |
| 12.12.2026 | P04a | Passwortwechsel mit Reset-Link und Origin-Prüfung umgesetzt. Alle 88 Tests, Systemcheck, Migrationsprüfung und Ruff im Windows-Docker-Setup bestanden. |
| 12.12.2026 | P04b | Reset-Anfrage und Reset-Mail über RQ umgesetzt. Alle 96 Tests, Systemcheck, Migrationsprüfung und Ruff im Windows-Docker-Setup bestanden. |
| 14.12.2026 | P04c | Aktivierung und Passwort-Reset im Kursfrontend geprüft. Testmail im IONOS-Postfach und Login nach Reset bestätigt. |
| 14.12.2026 | P05a | Kategorien, Videometadaten und Status mit PostgreSQL-Migration umgesetzt. Migration, 101 Tests, Migrationsprüfung und Ruff im Windows-Docker-Setup bestanden. |
| 14.12.2026 | P05b | Dateifelder, Speicherpfade und FFprobe-Prüfung umgesetzt. Migration, 113 Tests, Migrationsprüfung und Ruff im Windows-Docker-Setup bestanden. |
| 14.12.2026 | P05c | Kategorien und MP4-Upload im Admin umgesetzt. Browsertest mit 1080p und 720p bestätigt. 121 Tests, Migrationsprüfung und Ruff im Windows-Docker-Setup bestanden. |
| 14.12.2026 | P06a | HLS in drei Auflösungen und JPEG im privaten Arbeitsverzeichnis umgesetzt. Lokale FFmpeg-Ausgabe in drei Auflösungen und JPEG bestätigt. 130 Tests, Migrationsprüfung und Ruff im Windows-Docker-Setup bestanden. |
| 14.12.2026 | P06b | Admin-Upload, RQ-Worker, Statusübergänge und Bereinigung bei Verarbeitungsfehlern verbunden. Das vorhandene Testvideo erreichte lokal Ready. Migration, 141 Tests, Migrationsprüfung und Ruff im Windows-Docker-Setup bestanden. |
| 14.12.2026 | P06c | Wiederholung im Admin und Dateibereinigung nach dem Löschen lokal bestätigt. 149 Tests, Migrationsprüfung und Ruff im Windows-Docker-Setup bestanden. |
| 14.12.2026 | P07a | Authentifizierte Liste fertiger Videos nach API-Vertrag umgesetzt. Der Browsertest, 156 Tests, Migrationsprüfung und Ruff sind im Windows-Docker-Setup bestanden. |
| 14.12.2026 | P07b | Redis-Cache und Invalidierung nach Commit umgesetzt. Im Windows-Docker-Setup bestanden 165 Tests bei 99 % Coverage. Migrationsprüfung und Ruff sind sauber. |
| 15.12.2026 | P07c | Geschützte HLS-Playlists und Segmente für 480p, 720p und 1080p umgesetzt. Die API hat die FFmpeg-Ausgabe eines synthetischen Testclips in allen drei Auflösungen ausgeliefert. Im Windows-Docker-Setup bestanden 171 Tests bei 99 % Coverage sowie Migrationsprüfung und Ruff. |
| 15.12.2026 | P08a | Admin-Upload, RQ-Verarbeitung und Wiedergabe im unveränderten Kursfrontend unter Linux geprüft. Der Browser bestätigte alle drei Auflösungen, Pause, Zeitsprung und Vollbild. Nach Logout verweigerte die HLS-API den Zugriff. |
| 15.12.2026 | P08b | Aktivierung und Reset über lokales STARTTLS im Kursfrontend unter Linux bestätigt. Passwortänderungen beenden bestehende API-Sitzungen. Im Windows-Docker-Setup bestanden 172 Tests bei 99 % Coverage sowie Migrationsprüfung und Ruff. |
| 16.12.2026 | P09a | Frischen GitHub-Quellstand, originalen Entrypoint, Neustart und Abgabedokumentation geprüft. 172 Tests bei 99 % Coverage bestanden. |
| 19.12.2026 | P09b | Docker-Neubau, Start und Admin-Login unter Windows aus frischem Checkout von `c57d2ae` bestätigt. |

Die Ergebnisse stehen im [Testprotokoll](test_results.md). Den Abgleich mit der
Kurscheckliste hält der [Implementation Review](../IMPLEMENTATION_REVIEW.md) fest.
