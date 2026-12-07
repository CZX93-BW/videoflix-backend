# Videoflix – Projektverlauf

[Planungsübersicht](plan/00_START.plan.md)

## 07.12.2026 – Projektstart und Planung

Die Checkliste und die zehn API-Endpunkte bilden die Grundlage. Das offizielle Frontend wurde hinsichtlich Authentifizierung, E-Mail-Links, HLS-Player und Videometadaten geprüft. Die Docker-Vorlage stellt Python 3.12, FFmpeg, Gunicorn, PostgreSQL, Redis und Nginx bereit; der RQ-Worker startet im Backend-Container.

Die acht Interviewblöcke sind abgestimmt. Die Spezifikationen sind freigegeben. Technische Vertragslücken und Risiken sind separat erfasst. Bei der Gegenprüfung wurde die erste User-Migration P01 zugeordnet, damit das Entrypoint-Skript von Beginn an mit dem richtigen Modell arbeitet. Die Aktivierungsmail wurde P02 zugeordnet. Private Daten im Docker-Build-Kontext bleiben ein eigener Prüfpunkt. Die lokale Implementierung beginnt mit den Teilpaketen von P01.

## 07.12.2026 – Lokales Repository und GitHub

Der Projektordner wurde angelegt und Git auf main initialisiert. Die .gitignore ist
versioniert. Das öffentliche Repository ist als origin verbunden, main verfolgt
origin/main. Der lokale Stand und GitHub sind synchronisiert.

[Backend-Repository](https://github.com/CZX93-BW/videoflix-backend)

## 07.12.2026 – P01a, Projektbasis und Planung

Das erste Teilpaket übernimmt die freigegebenen Spezifikationen und die
Entwicklungsnotizen. Die README beschreibt den aktuellen Stand. P01b enthält
Django und das Benutzermodell, P01c ergänzt Docker und die Dienste.
P01a wurde lokal übernommen und versioniert.

## 07.12.2026 – P01b, Django und Benutzermodell

Das Django-Projekt und die Auth-App sind vorbereitet. Das eigene User Model ist
Teil der Initialmigration. Der Manager normalisiert E-Mail-Adressen und unterstützt
die Superuser-Erstellung der Kursvorlage. Django Admin verwendet den Benutzernamen.
PostgreSQL erzwingt die Eindeutigkeit der E-Mail-Adresse.

Die 19 Komponententests sind bestanden. Die Zeilenabdeckung liegt bei 100 %,
die Zweigabdeckung bei 91,7 %. Der [Testbericht](docs/development/test_results.md)
enthält die ausgeführten Prüfungen. Die lokale Übernahme steht aus, der vollständige
Dockerstart folgt in P01c.
