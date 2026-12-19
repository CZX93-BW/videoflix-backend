# Videoflix – Planungsübersicht

Stand 19.12.2026 · P09 abgeschlossen. Der frische Docker-Build unter Windows ist bestätigt.

Das Backend entsteht im Rahmen des letzten Backend-Projekts der Developer Akademie. Das Frontend wird separat betrieben und bleibt unverändert. Die Abgabe erfolgt als GitHub-Link zum Backend, nicht als öffentliches Deployment.

## Zeitrahmen

- Beginn: 07.12.2026 (erster Tag nur anteilig verfügbar).
- Ziel: Abschluss möglichst früh, spätestens 24.12.2026.
- Offizielle Frist: 05.01.2027.
- Richtwert: sieben Stunden täglich; 126 Stunden sind die rechnerische Obergrenze für 18 volle Tage, nicht das tatsächliche Restbudget.
- Angestrebt: Funktionsabschluss bis 18.12., Abnahmefähigkeit bis 21.12., Rest als Puffer.

## Dokumente

| Plan | Inhalt |
| --- | --- |
| [01](01_ANFORDERUNGEN.plan.md) | Anforderungen und Projektumfang |
| [02](02_ARCHITEKTUR.plan.md) | Komponenten und Zuständigkeiten |
| [03](03_DATENMODELL.plan.md) | Modelle und Integrität |
| [04](04_API_VERTRAG.plan.md) | Endpunkte und Responses |
| [05](05_AUTHENTIFIZIERUNG.plan.md) | Sicherheit und Account-Lebenszyklus |
| [06](06_EMAIL.plan.md) | Aktivierung und Passwort-Reset |
| [07](07_VIDEO_HLS.plan.md) | Upload, Konvertierung und Streaming |
| [08](08_REDIS_RQ.plan.md) | Cache und Jobs |
| [09](09_TESTPLAN.plan.md) | Tests und Qualitätsprüfungen |
| [10](10_DOCKER.plan.md) | Vorgegebenes Docker-Setup |
| [11](11_ARBEITSPAKETE.plan.md) | Reihenfolge, Zeit und Paketgrenzen |
| [12](12_ABNAHME.plan.md) | Abnahme und Dokumentation |

## Quellen und Stand

- Checkliste und API-Dokumentation, bereitgestellt am 07.12.2026; maßgeblich für die Abgabe.
- [Frontend](https://github.com/Developer-Akademie-Backendkurs/project.Videoflix/tree/eec23e014aabefacb22c02dbf1532aa3857ddd75): statische Analyse.
- [Docker-Material](https://github.com/Developer-Akademie-Backendkurs/material.videoflix-docker-files): statische Analyse der README, Compose-Datei, Dockerfile, Entrypoint, Nginx- und Umgebungsdateien.

Die Interviewentscheidungen sind eingearbeitet. P01 ist lokal geprüft und auf GitHub übertragen. P02a ergänzt die Kontoaktivierung und ist lokal im Windows-Docker-Setup geprüft. Die weitere Aufteilung steht im [Paketplan](11_ARBEITSPAKETE.plan.md). Ergänzungen zu nicht dokumentierten API-Fehlern und technischen Detailfragen sind als Vorschläge bzw. Prüfpunkte kenntlich gemacht. Die Prüfungen stehen im [Testprotokoll](../docs/development/test_results.md). Das Aktivierungsdesign wurde vor P02b visuell geprüft. P02b ergänzt HTML/Text-Mail und RQ-Versand und ist lokal im Windows-Docker-Setup geprüft. P02c verbindet Registrierung und Aktivierungsmail. P02c ist lokal im Windows-Docker-Setup geprüft. P03a ergänzt den API-Login mit JWT-Cookies und ist im Windows-Docker-Setup geprüft. P03b ergänzt Refresh und Access-Cookie-Prüfung. Beides ist im Windows-Docker-Setup geprüft. P03c ergänzt den Logout mit Refresh-Blacklist und ist im Windows-Docker-Setup geprüft. P04a ergänzt den Passwortwechsel mit Reset-Link und ist im Windows-Docker-Setup geprüft. P04b bindet die Reset-Anfrage und den Mailjob an und ist im Windows-Docker-Setup geprüft. P04c dokumentiert die manuelle Prüfung von Aktivierung, Login und Passwort-Reset im Kursfrontend sowie die IONOS-Zustellung. P05a ergänzt die Datenmodelle für Kategorien und Videos. Migration und 101 Tests sind im Windows-Docker-Setup bestanden. P05b ergänzt die Dateispeicherung und FFprobe-Validierung. Migration, 113 Tests, Migrationsprüfung und Ruff sind im Windows-Docker-Setup bestanden. P05c ergänzt die Kategorie-Verwaltung und den MP4-Upload im Admin. Der lokale Browsertest, 121 Tests, Migrationsprüfung und Ruff sind bestanden. P06a erzeugt HLS und Thumbnail im privaten Arbeitsverzeichnis. Die lokale Konvertierung, 130 Tests, Migrationsprüfung und Ruff sind bestanden. P06b verbindet den Admin-Upload mit dem RQ-Worker. Das lokale Testvideo erreichte Ready. Migration, 141 Tests, Migrationsprüfung und Ruff sind bestanden. P06c ergänzt die Wiederholung im Admin und die Bereinigung beim Löschen. Beides wurde lokal bestätigt. 149 Tests, Migrationsprüfung und Ruff sind bestanden. P07a liefert die authentifizierte Liste fertiger Videos. Der lokale Browsertest, 156 Tests, Migrationsprüfung und Ruff sind bestanden. P07b ergänzt den Cache und seine Invalidierung. Die [Entscheidungen](../docs/development/decisions.md) und [offenen Befunde](../docs/development/issues.md) werden mit der Umsetzung fortgeführt.
