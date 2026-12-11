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

P01 bis P03a sind lokal geprüft und bis 178cb29 auf GitHub übertragen.
P03b ist lokal geprüft. Als Nächstes folgt P03c mit Logout.
Die Ergebnisse stehen im [Testprotokoll](test_results.md).
