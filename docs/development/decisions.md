# Entscheidungen

[Planungsübersicht](../../plan/00_START.plan.md)

Stand 07.12.2026. Die Vorgaben aus dem Interview sind freigegeben. Ihre Umsetzung wird mit den jeweiligen Arbeitspaketen geprüft.

| ID | Entscheidung | Grund |
| --- | --- | --- |
| D-01 | Python 3.12, Django 5.2 LTS, PostgreSQL, Docker | Kompatibilität zur DA-Vorlage |
| D-02 | Custom AbstractUser mit internem Username und E-Mail-Login | API-Vertrag und Entrypoint |
| D-03 | SimpleJWT, HttpOnly, Access 30 min, Refresh 7 Tage, Blacklist | Frontend-Vertrag, Refresh alle 20 min |
| D-04 | Aktivierung 24 h, Reset 1 h, einmalig und zweckgetrennt | Account-Lebenszyklus |
| D-05 | Aktivierungstoken im Response beibehalten | Ausdrücklicher API-Vertrag trotz Sicherheitsrisiko |
| D-06 | Origin-Schutz und restriktives CORS | Frontend ohne CSRF-Header |
| D-07 | IONOS SMTP, Console lokal, LocMem Tests | Realer Versand und Abnahme ohne eigene Zugangsdaten |
| D-08 | Video und Category, Django Admin, vier Zustände | Keine zusätzlichen Upload-API-Endpunkte |
| D-09 | MP4 ab 1080p, H.264/AAC, drei HLS-Qualitäten, JPEG | Kursanforderungen, kein Upscaling |
| D-10 | Private Videoablage außerhalb MEDIA_ROOT | Unveränderte Nginx-Konfiguration |
| D-11 | Redis TTL 15 min, RQ default, 900 s, bis 3 Retries | Hintergrundaufgaben und Cache |
| D-12 | TDD, PostgreSQL-Testdatenbank, separate echte Integration, Branch Coverage | Nachvollziehbare Qualitätssicherung |
| D-13 | Kein öffentliches Deployment, nur Backend-Repo | Abgabeumfang |

Ergänzende Detailvorschläge zur Freigabe stehen in den jeweiligen Plänen und in [issues.md](issues.md).

## Umsetzung in P01b

Der AccountManager erweitert Djangos UserManager. Er erzeugt bei Bedarf einen
internen Benutzernamen und normalisiert die gesamte E-Mail-Adresse durch Trimmen
und Kleinschreibung. PostgreSQL erzwingt die Eindeutigkeit über `Lower(email)`.
Das Admin-Formular verwendet das eigene User Model und nimmt die E-Mail-Adresse
bereits beim Anlegen eines Accounts auf. Die Registrierung in P02 setzt den
Account auf inaktiv.

Die Staticfiles-Konfiguration verwendet `STORAGES` mit WhiteNoise. Der private
Dateispeicher liegt außerhalb von `MEDIA_ROOT` und bietet keine öffentliche URL.
Die Testkonfiguration nutzt eine eigene PostgreSQL-Testdatenbank und die
Redis-Datenbanken 2 und 3 für Queue und Cache.

## Umsetzung in P02a

Aktivierungslinks verwenden Djangos TimestampSigner über signing.dumps/loads.
Ein eigener Salt trennt den Zweck von anderen Tokens. Die Gültigkeit beträgt
24 Stunden und ist unabhängig von PASSWORD_RESET_TIMEOUT. Der Token ist an
Account-ID und aktuelle E-Mail-Adresse gebunden; geprüft wird ein inaktiver Account.

Prüfung und Aktivierung erfolgen in einer Transaktion mit select_for_update.
Damit kann auch bei parallelen Requests nur ein Aufruf erfolgreich aktivieren.
GET folgt dem API-Vertrag. HEAD und POST aktivieren keinen Account; OPTIONS bleibt
für Preflights verfügbar. Antworten werden nicht gecacht und setzen keine Cookies.

## Umsetzung in P02b

Die Mail wird aus zwei Django-Templates gebaut. Das Kurslogo ist als PNG per
Content-ID eingebettet. Dadurch sind weder externe Bildabrufe noch neue
Laufzeitabhängigkeiten notwendig. Anrede ohne Vornamen: „Videoflix user“.

RQ bekommt Account-ID und den bereits erzeugten Aktivierungstoken; der Versand
prüft beide erneut. Der bestehende Commit-Modus verhindert Jobs vor erfolgreichem
Commit. Temporäre SMTP-Fehler verwenden den Retry-Rückgabewert von RQ 3.0.1
(maximal drei unmittelbare Wiederholungen), permanente Fehler einen allgemeinen
Fehler ohne SMTP-Details. Ein gescheitertes Enqueue bleibt für den Aufrufer sichtbar.
P02c definiert dazu die API-Antwort und Wiederherstellung. Es gibt keine Outbox
und keinen zusätzlichen Queue-Dienst.

## P05a – Metadaten und Kategorien

Videos referenzieren genau eine Kategorie. `PROTECT` hält die Zuordnung beim
Löschversuch intakt. Kategorienamen sind eindeutig. PostgreSQL schützt außerdem
die Pflichtwerte und die zulässigen Videostatus. Die Sortierung verwendet den
absteigenden Primärschlüssel bei gleichem Erstellungsdatum.
