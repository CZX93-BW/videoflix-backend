# Befunde und Lösungen

[Planungsübersicht](../../plan/00_START.plan.md)

Die folgenden Punkte stammen aus der statischen Analyse vom 07.12.2026. Die Einträge enthalten die Ergebnisse aus P01b. Die lokale Übernahme und der vollständige Dockerstart werden gesondert bestätigt.

| ID | Befund | Vorgesehene Lösung / nächster Prüfschritt | Stand |
| --- | --- | --- | --- |
| I-01 | API-Fehlercodes teilweise nicht dokumentiert | Ergänzende Statuscodes in API-Plan freigeben | Offen |
| I-02 | Aktivierungstoken im Response macht E-Mail-Besitz nicht nachweisbar | Vertrag beibehalten, Risiko dokumentieren | Akzeptiertes Risiko |
| I-03 | Registrierung unterscheidet Erfolg und Duplikat | Allgemeine Fehler; verbleibende Enumeration-Grenze benennen | Offen / Vertragsgrenze |
| I-04 | Frontend ohne CSRF-Header, credentialed requests | Strikte Origin-Prüfung + CORS + Cookie-Flags testen | Offen |
| I-05 | Logout-UI prüft Response-Status nicht | Backend-Fehler und Cookie-Löschung unabhängig testen | Offen |
| I-06 | Blacklist sperrt Refresh, nicht Access | Sofortigen Widerruf bzw. Reset-Session-Strategie klären | Offen |
| I-07 | Nginx `/media/` öffentlich | Private Dateien auf Bind-Mount außerhalb MEDIA_ROOT | Offen |
| I-08 | HLS-URI mit Segment-Slash, DA nennt Media-Playlist Master | Manifest und Routen kompatibel machen | Offen |
| I-09 | Beispiel-Sortierung widerspricht Checkliste | DESC gemäß Checkliste | Geplant |
| I-10 | RQ-Worker ohne Scheduler | Unmittelbare Retries und echte Fehler-/Timeout-Tests | Offen |
| I-11 | 900 s Timeout und einzelne Queue | Kurze Testdateien, Laufzeit messen, bei Bedarf Job-Zuschnitt klären | Offen |
| I-12 | Entrypoint setzt username voraus | Manager nimmt username, email und password entgegen. Admin-Login und Benutzeranlage sind mit PostgreSQL getestet | Komponententests bestanden, Dockerstart offen |
| I-13 | DA-README nutzt ältere Staticfiles-Einstellung | STORAGES mit WhiteNoise konfiguriert. collectstatic auf Alpine ausgeführt | Komponententest bestanden |
| I-14 | Floating Image-Tags und Alpine | Tatsächliche Versionen erfassen; Paketinstallation testen | Offen |
| I-15 | .dockerignore berücksichtigt .venv/private Daten nicht explizit | Build-Kontext sauber halten; Persistenz/Rebuild prüfen | Offen |
| I-16 | Definition Mindestauflösung, Uploadgröße und Dauer noch nicht vollständig | Validierungsgrenzen vor P05 konkretisieren | Offen |
| I-17 | E-Mail-Designbilder noch nicht visuell geprüft; SMTP-Postfach nicht verifiziert | Vor P04 Bilder ansehen und IONOS einrichten | Offen |
| I-18 | Enqueue-Fehler, Cache-Race und Worker-Abbruch | Recovery und sichere Invalidierung in Pakettests nachweisen | Offen |
| I-19 | Lizenz enthält Bedingungen und Laufzeitklausel | Attribution und Lizenzumfang für Abgabe/Weiterverwendung prüfen | Offen |
| I-20 | P01-Dockerstart vor Custom User Model hätte Standard-User migriert | AUTH_USER_MODEL und Initialmigration sind in P01b enthalten. Die Migration auf leerer PostgreSQL-Datenbank wurde geprüft | Komponententest bestanden, Dockerstart offen |
| I-21 | Docker COPY kann private Medien im Build-Kontext ins Image übernehmen | Vor Rebuild privaten Build-Kontext prüfen und sichere Vorgehensweise festlegen | Offen |

Neue Befunde mit Datum, Reproduktion, Ursache, tatsächlich umgesetzter Lösung und Testnachweis ergänzen.
