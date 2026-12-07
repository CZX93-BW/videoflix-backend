# Abnahme und Dokumentation

[Planungsübersicht](00_START.plan.md)

## Funktionale Abnahme

- [ ] US-01: Registrierung, inaktiver Account, E-Mail-Design und vollständiger Aktivierungsflow.
- [ ] US-02: Aktiver Account kann sich anmelden; ungültige und inaktive Accounts nicht.
- [ ] US-03: Logout, Cookie-Löschung, gesperrter Refresh nicht mehr verwendbar.
- [ ] US-04: Reset ohne Account-Auskunft; neue Zugangsdaten funktionieren; alter Link nicht.
- [ ] US-05: Authentifizierte Videoliste mit Genres, Thumbnails, DESC-Sortierung; unverändertes Dashboard zeigt Inhalte.
- [ ] US-06: 480p, 720p, 1080p, Wiedergabe, Pause, Seek, Vollbild im unveränderten Player.
- [ ] US-07: Deployment-Abgrenzung dokumentiert; kein öffentliches Frontend-Hosting.
- [ ] Alle zehn Endpunkte mit dokumentierten Responses, Statuscodes, Berechtigungen und MIME-Types geprüft.

## Technische Abnahme

- [ ] Unveränderte DA-Docker-Dateien; Start aus frischem Checkout und lokaler Beispielkonfiguration.
- [ ] PostgreSQL, Redis-Cache und echte RQ-Hintergrundverarbeitung nachgewiesen.
- [ ] FFmpeg konvertiert echte Testdatei; Admin-Upload und Wiederholung funktionieren.
- [ ] Private Videodateien nicht direkt über Nginx abrufbar.
- [ ] RQ-Fehler, Timeout und Cleanup überprüft; Sicherheitsrisiken transparent beschrieben.
- [ ] 95 % Mindest-Zeilenabdeckung, 100 % als Ziel; Branch Coverage dokumentiert.
- [ ] Ruff, Django check, Migrationen, Funktionslänge, ungenutzter Code geprüft.
- [ ] `.env` und Mediendateien nicht im Repository; `.env.example` ohne Geheimnisse.
- [ ] E-Mail- und FFmpeg-Dokumentationen praktisch nachvollzogen.
- [ ] Backend-Repository ohne Frontend; Lizenz-/Attributionsvorgaben für übernommene Materialien beachtet.

## Dokumentationsstruktur

README (Englisch) orientiert sich an Quizzly: zentrierter Titel und Stack, Inhaltsverzeichnis, Features and stack, Requirements, Quickstart (Windows CMD, Linux, macOS), Local configuration, Start, Frontend and demo, API endpoints, Development approach, Quality assurance, Project documentation, Troubleshooting, Scope. Nur nachgewiesene Funktionen und Versionsstände nennen. Plattformen ohne getesteten Clean Start ausdrücklich kennzeichnen.

Neben den deutschen Planungs- und Entwicklungsnotizen werden zum Abschluss technische Dokumente unter `docs/` mit Inhaltsverzeichnis und Rückverlinkung zur README zusammengeführt. Vorgesehen nach Quizzly:

| Datei | Inhalt |
| --- | --- |
| ARCHITECTURE.md | Komponenten und Laufzeit |
| DATA_MODEL.md | Modelle und Constraints |
| AUTH_AND_PERMISSIONS.md | Authentifizierung und Sicherheitsgrenzen |
| API_REFERENCE.md | Vertrag und Beispiele |
| EMAIL_SERVICE.md | Versand, Templates, Konfiguration |
| VIDEO_PROCESSING.md | Upload, FFmpeg, HLS, Storage |
| BACKGROUND_TASKS.md | Redis, RQ, Lifecycle |
| DESIGN_DECISIONS.md | Tatsächlich umgesetzte Entscheidungen |
| TESTING.md | Testbefehle und belegte Ergebnisse |
| DEMO_FLOW.md | Lokale Browser-Abnahme |
| IMPLEMENTATION_REVIEW.md | Anforderungs-zu-Code-/Test-Zuordnung |
| ISSUES_AND_SOLUTIONS.md | Befunde, Ursachen, Lösungen und offene Grenzen |

`process.md` im Projektstamm führt die Chronologie. Abschlussdokumente entstehen aus realen Implementierungs- und Testergebnissen, nicht aus Annahmen. Die Sprache der technischen Abschlussdokumente wird entsprechend der Quizzly-Referenz und den Projektvorgaben beim finalen Dokumentationsabgleich festgelegt.
