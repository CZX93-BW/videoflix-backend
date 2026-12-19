# Abnahme und Dokumentation

[Planungsübersicht](00_START.plan.md)

## Funktionale Abnahme

- [x] US-01: Backend-Registrierung, inaktiver Account, E-Mail-Design und vollständiger Aktivierungsflow.
- [x] US-02: Aktiver Account kann sich anmelden. Ungültige und inaktive Accounts werden abgewiesen.
- [x] US-03: Logout, Cookie-Löschung und Sperrung des vorgelegten Refresh-Tokens.
- [x] US-04: Reset mit einheitlicher Antwort, einmaligem Link und erfolgreichem Login mit neuem Passwort.
- [x] US-05: Authentifizierte Videoliste mit Genres, Thumbnails und DESC-Sortierung im Kursfrontend.
- [x] US-06: 480p, 720p, 1080p, Wiedergabe, Pause, Seek und Vollbild im Kursfrontend.
- [x] US-07: Lokaler Abgabeumfang und Trennung vom Kursfrontend dokumentiert.
- [x] Alle zehn Endpunkte mit dokumentierten Responses, Statuscodes, Berechtigungen und MIME-Types geprüft.

Der [Abgleich mit der Kurscheckliste](../docs/IMPLEMENTATION_REVIEW.md) enthält
auch die beobachtete Abweichung im vorgegebenen Registrierungsformular.

## Technische Abnahme

- [x] Unveränderte DA-Docker-Dateien, gültige Compose-Konfiguration und Komponentenstart mit frischem Quellstand und neuer `.env` geprüft.
- [x] Frischer Build und Start mit Docker Desktop unter Windows sowie Admin-Login mit `c57d2ae` bestätigt.
- [x] PostgreSQL, Redis-Cache und echte RQ-Hintergrundverarbeitung nachgewiesen.
- [x] FFmpeg konvertiert echte Testdatei. Admin-Upload und Wiederholung sind geprüft.
- [x] Private Videodateien bleiben außerhalb des öffentlichen Nginx-Medienpfads.
- [x] RQ-Fehler, Timeout und Cleanup überprüft. Sicherheitsgrenzen dokumentiert.
- [x] 95 % Mindest-Zeilenabdeckung erreicht. Branch Coverage im Testprotokoll ausgewiesen.
- [x] Ruff, Django-Systemcheck, Migrationen und Funktionslänge geprüft.
- [x] Frischer GitHub-Quellstand ohne `.env`, private Medien und Frontend. `.env.example` enthält leere Felder für Geheimnisse.
- [x] E-Mail- und FFmpeg-Dokumentationen praktisch nachvollzogen.
- [x] Kursmaterialien in der README benannt, Lernlizenz und Attribution beigefügt.

## Dokumentationsstruktur

README (Englisch) orientiert sich an Quizzly: zentrierter Titel und Stack, Inhaltsverzeichnis, Features and stack, Requirements, Quickstart (Windows CMD, Linux, macOS), Local configuration, Start, Frontend and demo, API endpoints, Development approach, Quality assurance, Project documentation, Troubleshooting, Scope. Nur nachgewiesene Funktionen und Versionsstände nennen. Plattformen ohne getesteten Clean Start ausdrücklich kennzeichnen.

Der englische [Dokumentationsindex](../README.md#project-documentation) bündelt
zwölf Fachseiten nach der Struktur von Quizzly und Coderr. Architektur,
Datenmodell, Authentifizierung, API, Tests und Entscheidungen haben eigene
Seiten. E-Mail, HLS und Hintergrundjobs sind als Videoflix-spezifische Themen
dokumentiert. Die [Demo-Anleitung](../docs/DEMO_FLOW.md) beschreibt den Clean
Start und die lokale Vorführung. Der [Implementation Review](../docs/IMPLEMENTATION_REVIEW.md)
ordnet die Kursanforderungen den Nachweisen zu. [process.md](../process.md)
hält die Chronologie fest.
