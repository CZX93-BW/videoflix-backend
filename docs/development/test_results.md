# Testergebnisse

[Testplan](../../plan/09_TESTPLAN.plan.md)

## 07.12.2026 · Projektstart und P01a

| Prüfung | Ergebnis | Nachweis |
| --- | --- | --- |
| Lokaler Git-Stand | Arbeitsverzeichnis sauber | Übermittelte Ausgabe von git status -sb |
| GitHub-Verbindung | main verfolgt origin/main und ist synchronisiert | Übermittelte Ausgaben von git remote -v, git push -u origin main und git status -sb |
| P01a-Patch | Auf einer separaten Kopie mit der vorhandenen .gitignore anwendbar | git apply --check und anschließender Dateivergleich |
| Dokumentationsverweise | Relative Dateiverweise geprüft | Alle verlinkten Projektdateien sind im Paket enthalten |

P01a wurde lokal angewendet und versioniert. Das GitHub-Repository enthält den
Dokumentationsstand in Revision `941272a`.

## 07.12.2026 · P01b

| Prüfung | Ergebnis |
| --- | --- |
| Django-Tests | 19 bestanden. Geprüft sind unter anderem Kontoerstellung, Passwort-Hashing, Admin-Login und die Datenbankprüfung auf doppelte E-Mail-Adressen. |
| Zeilenabdeckung | 147 von 147 Anweisungen ausgeführt, 100 %. |
| Zweigabdeckung | 11 von 12 Zweigen ausgeführt, 91,7 %. Offen ist der Importfall von manage.py. |
| Kombinierte Coverage | 99,4 %. Generierte Migrationen und Testdateien sind von der Messung ausgenommen. |
| Migrationen | Initialmigration auf leerer PostgreSQL-Datenbank erfolgreich. makemigrations --check --dry-run meldet keine Abweichung. |
| Django-Systemcheck | Keine Fehler. |
| Staticfiles | collectstatic mit WhiteNoise erfolgreich. |
| Ruff | Lint und Formatprüfung bestanden. |
| Funktionslänge | Eigene Funktionskörper erfüllen die Grenze von 14 Zeilen. Docstrings und Tests sind ausgenommen. |

Die Komponententests liefen mit Python 3.12.16, Django 5.2.20 und Alpine 3.24.4
gegen eine separate PostgreSQL-19.0-Instanz. Die Testdatenbank wurde durch Django
angelegt und nach dem Testlauf entfernt. Die Datenbankzugriffe waren echt.

Die lokale Übernahme und Ausführung auf Windows stehen aus. Der vollständige
Docker-Compose-Start wird mit P01c geprüft.
