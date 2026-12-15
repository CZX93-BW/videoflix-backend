# Befunde und Lösungen

[Planungsübersicht](../../plan/00_START.plan.md)

Die folgenden Punkte stammen aus der statischen Analyse vom 07.12.2026 und den anschließenden Tests. Stand 08.12.2026 sind die Komponentenprüfungen und der lokale Dockerstart samt Neuerstellen der Container unter Windows dokumentiert.

| ID | Befund | Vorgesehene Lösung / nächster Prüfschritt | Stand |
| --- | --- | --- | --- |
| I-01 | API-Fehlercodes teilweise nicht dokumentiert | Ergänzende Statuscodes in API-Plan freigeben | Offen |
| I-02 | Aktivierungstoken im Response macht E-Mail-Besitz nicht nachweisbar | Vertrag beibehalten, Risiko dokumentieren | Akzeptiertes Risiko |
| I-03 | Registrierung unterscheidet Erfolg und Duplikat | Eingabe- und Duplikatfehler liefern denselben 400-Body. Die Unterscheidung zwischen 201 und 400 bleibt. | Vertragsgrenze dokumentiert |
| I-04 | Frontend ohne CSRF-Header, credentialed requests | Origin-Prüfung, CORS und Cookie-Attribute im Backend geprüft. Registrierung, Login, Reset und Wiedergabe im Kursfrontend bestätigt. | Geprüft |
| I-05 | Logout-UI prüft Response-Status nicht | Cookie-Ablauf im Backend und regulärer Logout im Kursfrontend bestätigt. Die Statusanzeige bei Fehlern bleibt eine Grenze des Kursfrontends. | Erfolgspfad geprüft |
| I-06 | Logout sperrt den aktuellen Refresh-Token. Access-Tokens haben eine eigene Laufzeit. | Passwortänderungen beenden bestehende API-Sitzungen. Der Logout sperrt die aktuelle Refresh-Sitzung und abgelaufene Access-Tokens werden abgelehnt. | Reset-Strategie umgesetzt und geprüft |
| I-07 | Nginx `/media/` öffentlich | Private Dateien liegen außerhalb von `MEDIA_ROOT`. P08a prüfte den direkten Medienpfad und den API-Zugriff über Nginx. | Geprüft |
| I-08 | HLS-URI mit Segment-Slash, DA nennt Media-Playlist Master | P07c liefert Media-Playlists mit passenden Segment-URLs. P08a bestätigte die Wiedergabe in drei Auflösungen. | Geprüft |
| I-09 | Beispiel-Sortierung widerspricht Checkliste | Videoliste sortiert neueste Videos zuerst. API-Tests aus P07a prüfen Reihenfolge und Gleichstand. | Geprüft |
| I-10 | RQ-Worker ohne Scheduler | Unmittelbare Mail-Retries mit echtem Worker geprüft; Video-Timeouts folgen | Für Mail geprüft |
| I-11 | 900 s Timeout und einzelne Queue | Kurze Testdateien, Laufzeit messen, bei Bedarf Job-Zuschnitt klären | Offen |
| I-12 | Entrypoint setzt username voraus | Manager unterstützt die Vorlage. Ersterstellung, Erkennung des bestehenden Accounts und Admin-Login lokal bestätigt | Gelöst und geprüft |
| I-13 | DA-README nutzt ältere Staticfiles-Einstellung | STORAGES mit WhiteNoise konfiguriert. collectstatic beim ersten Start und nach Neuerstellen der Container erfolgreich | Gelöst und geprüft |
| I-14 | Floating Image-Tags und Alpine | Paketinstallation und lokaler Build bestanden. Genaue lokale Image-Versionen zur Abnahme erfassen | Teilweise geprüft |
| I-15 | .dockerignore berücksichtigt .venv/private Daten nicht explizit | Build-Kontext sauber halten; Persistenz/Rebuild prüfen | Offen |
| I-16 | Mindestauflösung, Uploadgröße und Dauer | P05b definiert 1080 Pixel sichtbare Höhe, 250 MiB und fünf Minuten. Verarbeitungszeit in P06 prüfen. | Erledigt |
| I-17 | E-Mail-Design und SMTP | IONOS-Zustellung in P04c bestätigt. P08b prüfte beide Link-Flows per lokalem STARTTLS und die empfangenen HTML-Mails in Chrome bei 360 und 1280 Pixeln. | Versand und Browserdarstellung geprüft |
| I-18 | Enqueue-Fehler, Cache-Race und Worker-Abbruch | Registrierung meldet Enqueue-Fehler mit 503. Admin kann für dasselbe inaktive Konto erneut einreihen. Cache und Videojobs folgen. | Für Registrierung geprüft |
| I-19 | Kursmaterialien haben eine eigene Lernlizenz | Quellen, Kursattribution und unveränderte Lernlizenz sind beigefügt. Eine weitere Nutzung außerhalb der Kursabgabe ist eine eigene Entscheidung. | Herkunft für die Kursabgabe dokumentiert |
| I-20 | P01-Dockerstart vor Custom User Model hätte Standard-User migriert | AUTH_USER_MODEL und Initialmigration vor dem ersten Start eingebunden. Lokale Migrationen und Admin-Login erfolgreich | Gelöst und geprüft |
| I-21 | Docker COPY kann private Medien im Build-Kontext ins Image übernehmen | Vor Rebuild privaten Build-Kontext prüfen und sichere Vorgehensweise festlegen | Offen |
| I-22 | Der Bind-Mount übernimmt die Ausführungsrechte des lokalen Entrypoint-Skripts | Ausführungsrecht im Paket gesetzt. chmod +x ist im Linux-/macOS-Setup beschrieben | Komponentenstart und Windows-Dockerstart bestanden; Linux-/macOS-Host ungeprüft |
| I-23 | Docker-Client erreicht die Pipe dockerDesktopLinuxEngine nicht | Beim ersten Aufruf war die Linux-Engine nicht erreichbar. Nach der Anzeige Engine running in Docker Desktop war der Build erfolgreich | Am 08.12.2026 behoben |
| I-24 | Registrierungsbutton im Kursfrontend bleibt bei leeren Feldern aktiv | Bei 390 und 1280 Pixeln geprüft. Die Formularprüfung blockiert den unvollständigen Request. Das Backend prüft Pflichtfelder ebenfalls. | Abweichung im vorgegebenen Frontend |

Neue Befunde mit Datum, Reproduktion, Ursache, tatsächlich umgesetzter Lösung und Testnachweis ergänzen.
