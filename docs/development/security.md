# Sicherheit

[Authentifizierungsplan](../../plan/05_AUTHENTIFIZIERUNG.plan.md)

Stand P01a. Die Übersicht beschreibt die vorgesehenen Maßnahmen und ihre Grenzen. Die Implementierung und ihre Prüfung folgen in den jeweiligen Arbeitspaketen.

| Bereich | Geplante Maßnahme | Bekannte Grenze |
| --- | --- | --- |
| Account | E-Mail-Eindeutigkeit, Hashing, allgemeine Fehler | Registrierung verrät durch Erfolg/Fehler möglicherweise Account-Existenz |
| Aktivierung | Einmalig, 24 h, zweckgebunden | Token im Registrierungsresponse ermöglicht Umgehung des Mailbesitznachweises |
| Reset | Einmalig, 1 h, generische Antwort | Timing und Widerruf bestehender Sessions prüfen |
| JWT | HttpOnly, Refresh-Blacklist, Access 30 min | Kopierter Access kann nach Logout bis zum Ablauf gültig bleiben |
| CSRF | Origin-Prüfung, CORS-Allowlist, Cookie-Flags | Lokales HTTP ohne Secure, GET-Aktivierung mit Token |
| Video | Auth vor Dateizugriff, Allowlist und privater Storage | Kein DRM; bereits ausgelieferte Daten können gespeichert werden |
| Secrets | Private .env, sichere Logs, keine echten Daten im Repo | Console-Mail nur lokal, RQ-Payload enthält ggf. vertrauliche Informationen |
| Missbrauch | Eingabevalidierung, begrenzte Jobs, Logging | Keine Rate Limits laut API-Vertrag; kein Produktionsbetrieb |

Nachweis jeweils über Tests und Browser-/Docker-Prüfung ergänzen. Kein öffentliches Hosting vorgesehen.
