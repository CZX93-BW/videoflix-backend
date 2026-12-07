# Anforderungen

[Planungsübersicht](00_START.plan.md)

## Funktionale Anforderungen

| ID | Anforderung | Abnahmekriterium |
| --- | --- | --- |
| US-01 | Registrierung mit E-Mail, Passwort, Bestätigung | Inaktiver, eindeutiger Account; Aktivierungsmail mit Frontend-Link; Aktivierung vor erstem Login; allgemeine Fehler |
| US-02 | Anmeldung | Nur aktive Accounts mit gültigen Daten erhalten JWT-Cookies; keine spezifischen Hinweise auf Account oder Passwort |
| US-03 | Abmeldung | Refresh-Token gesperrt; beide Cookies gelöscht; keine weitere Erneuerung mit gesperrtem Token |
| US-04 | Passwort-Reset | Gleiche öffentliche Antwort bei vorhandener und unbekannter E-Mail; responsive Mail; gültiger einmaliger Link; neues Passwort ersetzt altes |
| US-05 | Dashboard | Authentifizierte Liste fertiger Videos mit ID, Datum, Titel, Beschreibung, Thumbnail-URL und Genre; neueste zuerst |
| US-06 | Wiedergabe | Authentifizierte VOD-Playlists und TS-Segmente in 480p, 720p, 1080p; Auswahl und Wiedergabe im Frontend |
| US-07 | Rechtliche Informationen | Nur bei eigenständigem Deployment Inhalte ergänzen; hier keine Veröffentlichung des Frontends |

## Technische Anforderungen

| ID | Vorgabe |
| --- | --- |
| T-01 | Python 3.12 im Container, Django 5.2 LTS und DRF; Frontend getrennt über REST |
| T-02 | PostgreSQL, kein SQLite für Laufzeit oder DB-Integrationstests |
| T-03 | Redis für tatsächliches Caching der Videometadaten; Django RQ für aufwendige Tasks |
| T-04 | FFmpeg/FFprobe für HLS und Thumbnails |
| T-05 | Docker-Start mit unveränderten DA-Dateien; Nginx, Gunicorn, RQ, PostgreSQL, Redis |
| T-06 | Funktionslänge maximal 14 Zeilen, Tests und Docstrings ausgenommen; eine Aufgabe pro Funktion |
| T-07 | PEP8, snake_case für Funktionen, verständliche Namen; kein ungenutzter oder auskommentierter Code; keine Debug-Prints im eigenen Code |
| T-08 | Views übernehmen Request/Response; Verarbeitung in Services, Hilfsfunktionen in passenden utils.py/functions.py |
| T-09 | Aussagekräftige README und technische Dokumentation; eigene Geheimnisse nur lokal, Beispielkonfiguration ohne gültige Zugangsdaten |
| T-10 | TDD, mindestens 95 % Zeilenabdeckung, Ziel 100 %, Branch Coverage erfassen; Ruff |
| T-11 | Selbstständige Auseinandersetzung mit offizieller Django-E-Mail-, FFmpeg-/HLS- und RQ-Dokumentation |

## Ergänzungen aus dem Interview

- Django Admin verwaltet Kategorien und Videos; keine zusätzlichen öffentlichen Upload-Endpunkte.
- MP4-Quelldateien mindestens 1080p, keine künstliche Hochskalierung. Die Definition für ungewöhnliche Seitenverhältnisse wird vor der Implementierung konkretisiert.
- Authentifizierter Dateizugriff; öffentlich erreichbar sind nur Thumbnails, nicht Videodateien.
- IONOS SMTP für realen Versand; Console-Backend für lokale Abnahme ohne Zugangsdaten; LocMem für Tests.
- Verarbeitungsstatus Pending, Processing, Ready, Failed; Fehlerbehandlung und erneute Verarbeitung im Admin.
- Keine öffentliche Demo. Keine Streaming-Inhalte ohne entsprechende Nutzungsrechte.

## Abgrenzung

Kein Frontend-Umbau, keine Zahlungsfunktionen, keine Benutzerprofile, keine Empfehlungen, kein Live-Streaming und kein adaptiver Master-Playlist-Endpunkt zusätzlich zum API-Vertrag. Responsive UI und Player-Funktionen werden im vorhandenen Frontend geprüft; sie sind keine neuen Backend-Funktionen. Rechtliche Seiten für ein öffentliches Deployment werden nicht umgesetzt.
