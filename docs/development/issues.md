# Befunde und Lösungen

[Planungsübersicht](../../plan/00_START.plan.md)

Die folgenden Punkte stammen aus der statischen Analyse vom 07.12.2026 und den anschließenden Tests. Stand 08.12.2026 sind die Komponentenprüfungen und der lokale Dockerstart samt Neuerstellen der Container unter Windows dokumentiert.

| ID | Befund | Vorgesehene Lösung / nächster Prüfschritt | Stand |
| --- | --- | --- | --- |
| I-01 | API-Fehlercodes teilweise nicht dokumentiert | Ergänzende Statuscodes in API-Plan freigeben | Offen |
| I-02 | Aktivierungstoken im Response macht E-Mail-Besitz nicht nachweisbar | Vertrag beibehalten, Risiko dokumentieren | Akzeptiertes Risiko |
| I-03 | Registrierung unterscheidet Erfolg und Duplikat | Eingabe- und Duplikatfehler liefern denselben 400-Body. Die Unterscheidung zwischen 201 und 400 bleibt. | Vertragsgrenze dokumentiert |
| I-04 | Frontend ohne CSRF-Header, credentialed requests | Origin-Prüfung, CORS und Cookie-Attribute sind im Backend geprüft. Registrierung, Login und Reset liefen im Kursfrontend. Der vollständige Browsertest folgt in P08. | Teilweise im Browser geprüft |
| I-05 | Logout-UI prüft Response-Status nicht | Backend-Fehler und Cookie-Ablauf in P03c geprüft. Die Anzeige im Browser wird separat geprüft. | Backend geprüft |
| I-06 | Blacklist sperrt Refresh, nicht Access | Sofortigen Widerruf bzw. Reset-Session-Strategie klären | Offen |
| I-07 | Nginx `/media/` öffentlich | Private Dateien auf Bind-Mount außerhalb MEDIA_ROOT | Offen |
| I-08 | HLS-URI mit Segment-Slash, DA nennt Media-Playlist Master | Manifest und Routen kompatibel machen | Offen |
| I-09 | Beispiel-Sortierung widerspricht Checkliste | DESC gemäß Checkliste | Geplant |
| I-10 | RQ-Worker ohne Scheduler | Unmittelbare Mail-Retries mit echtem Worker geprüft; Video-Timeouts folgen | Für Mail geprüft |
| I-11 | 900 s Timeout und einzelne Queue | Kurze Testdateien, Laufzeit messen, bei Bedarf Job-Zuschnitt klären | Offen |
| I-12 | Entrypoint setzt username voraus | Manager unterstützt die Vorlage. Ersterstellung, Erkennung des bestehenden Accounts und Admin-Login lokal bestätigt | Gelöst und geprüft |
| I-13 | DA-README nutzt ältere Staticfiles-Einstellung | STORAGES mit WhiteNoise konfiguriert. collectstatic beim ersten Start und nach Neuerstellen der Container erfolgreich | Gelöst und geprüft |
| I-14 | Floating Image-Tags und Alpine | Paketinstallation und lokaler Build bestanden. Genaue lokale Image-Versionen zur Abnahme erfassen | Teilweise geprüft |
| I-15 | .dockerignore berücksichtigt .venv/private Daten nicht explizit | Build-Kontext sauber halten; Persistenz/Rebuild prüfen | Offen |
| I-16 | Mindestauflösung, Uploadgröße und Dauer | P05b definiert 1080 Pixel sichtbare Höhe, 250 MiB und fünf Minuten. Verarbeitungszeit in P06 prüfen. | Erledigt |
| I-17 | E-Mail-Design und SMTP | SMTP-Zustellung und Nutzung der Links über IONOS geprüft. Vergleich der Maildarstellung auf schmalen Geräten steht aus. | Versand geprüft |
| I-18 | Enqueue-Fehler, Cache-Race und Worker-Abbruch | Registrierung meldet Enqueue-Fehler mit 503. Admin kann für dasselbe inaktive Konto erneut einreihen. Cache und Videojobs folgen. | Für Registrierung geprüft |
| I-19 | Lizenz enthält Bedingungen und Laufzeitklausel | Attribution und Lizenzumfang für Abgabe/Weiterverwendung prüfen | Offen |
| I-20 | P01-Dockerstart vor Custom User Model hätte Standard-User migriert | AUTH_USER_MODEL und Initialmigration vor dem ersten Start eingebunden. Lokale Migrationen und Admin-Login erfolgreich | Gelöst und geprüft |
| I-21 | Docker COPY kann private Medien im Build-Kontext ins Image übernehmen | Vor Rebuild privaten Build-Kontext prüfen und sichere Vorgehensweise festlegen | Offen |
| I-22 | Der Bind-Mount übernimmt die Ausführungsrechte des lokalen Entrypoint-Skripts | Ausführungsrecht im Paket gesetzt. chmod +x ist im Linux-/macOS-Setup beschrieben | Komponentenstart und Windows-Dockerstart bestanden; Linux-/macOS-Host ungeprüft |
| I-23 | Docker-Client erreicht die Pipe dockerDesktopLinuxEngine nicht | Beim ersten Aufruf war die Linux-Engine nicht erreichbar. Nach der Anzeige Engine running in Docker Desktop war der Build erfolgreich | Am 08.12.2026 behoben |

Neue Befunde mit Datum, Reproduktion, Ursache, tatsächlich umgesetzter Lösung und Testnachweis ergänzen.
