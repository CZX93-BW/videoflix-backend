# Sicherheit

[Authentifizierungsplan](../../plan/05_AUTHENTIFIZIERUNG.plan.md)

Stand P08b. Die Übersicht fasst die geprüften Schutzmaßnahmen und bekannten Grenzen der lokalen Kursabgabe zusammen. Die Aktivierung prüft Signatur, Zweck, Alter, Konto und E-Mail-Adresse. Eine Transaktion mit Zeilensperre schützt die einmalige Verwendung bei parallelen Requests.

| Bereich | Umgesetzte Maßnahme | Bekannte Grenze |
| --- | --- | --- |
| Account | E-Mail-Eindeutigkeit, Hashing, allgemeine Fehler | Registrierung verrät durch Erfolg/Fehler möglicherweise Account-Existenz |
| Aktivierung | Einmalig, 24 h, zweckgebunden | Token im Registrierungsresponse ermöglicht Umgehung des Mailbesitznachweises |
| Reset | Einmalig, eine Stunde gültig, generische Antwort. Passwortänderung beendet bestehende API-Sitzungen. | Antwortzeiten können zwischen bekannten und unbekannten Adressen abweichen. |
| JWT | HttpOnly, Refresh-Blacklist, Access 30 min | Kopierter Access kann nach Logout bis zum Ablauf gültig bleiben |
| CSRF | Origin-Prüfung, CORS-Allowlist, Cookie-Flags | Lokales HTTP ohne Secure, GET-Aktivierung mit Token |
| Video | Auth vor Dateizugriff, Allowlist und privater Storage | Kein DRM; bereits ausgelieferte Daten können gespeichert werden |
| Secrets | Private .env, sichere Logs, keine echten Daten im Repo | Console-Mail nur lokal, RQ-Payload enthält ggf. vertrauliche Informationen |
| Missbrauch | Eingabevalidierung, begrenzte Jobs, Logging | Keine Rate Limits laut API-Vertrag; kein Produktionsbetrieb |

Die Testläufe stehen im [Testprotokoll](test_results.md). Der Abgabeumfang ist ein lokal betriebenes Backend.

## P02b – Versand

Vor dem Versand werden Accountstatus, E-Mail-Bindung und Tokenalter erneut geprüft.
Templates maskieren die HTML-Anrede. RQ zeigt einen generischen Jobtitel, und
permanente SMTP-Fehler enthalten keine Antwort des Mailservers. Account-ID und
Token bleiben trotzdem intern in Redis vorhanden; RQ-Admin und Redis sind keine
öffentlichen Schnittstellen. Console-Mail enthält bewusst den vollständigen Link
und darf nur lokal eingesetzt werden. Die Prüfung vor dem Versand verhindert
keine Zustandsänderung während des anschließenden SMTP-Aufrufs; ein inzwischen
ungültiger Link wird weiterhin vom Aktivierungsendpunkt abgelehnt.

## P02c – Registrierung

Der POST akzeptiert nur den exakt konfigurierten Origin. Fehlende, nicht erlaubte
und `null`-Origins liefern 403. CORS-Preflights bleiben möglich. Der Response mit
Aktivierungstoken erhält `no-store` und setzt keine Cookies. Duplikate und sonstige
ungültige Registrierungen liefern denselben allgemeinen 400-Fehler. Die
Unterscheidung zwischen 201 und 400 bleibt laut Kursvertrag bestehen.

## P03a – Login

Registrierung und Login verwenden dieselbe Origin-Prüfung. Bei falschem Passwort,
unbekannter E-Mail oder inaktivem Konto antwortet der Login einheitlich mit 401.
Bei unbekannten Konten gleicht ein Hash-Durchlauf die Passwortarbeit an. Das ist
keine Garantie für identische Antwortzeiten. Erfolgreicher Login gibt die Tokens
in HttpOnly-Cookies aus. Antworten erhalten `no-store`. Refresh, Blacklist beim Logout und Prüfung des Access-Cookies gehören zu den
folgenden Teilpaketen.

## P03b – Refresh

Der Refresh prüft den Origin und liest ausschließlich den Refresh-Cookie.
Abgelaufene, gesperrte und für inaktive oder gelöschte Konten ausgestellte
Tokens werden abgelehnt. Geschützte Endpunkte akzeptieren den gültigen
Access-Cookie eines aktiven Kontos. Der Access-Token wird beim Refresh gemäß
Kursvertrag zusätzlich im JSON ausgegeben. Das Response-JSON darf nicht in
Logs oder dauerhaftem Browserspeicher landen. Antworten erhalten `no-store`.

## P03c – Logout

Der Logout sperrt den vorgelegten Refresh-Token. Die Antwort lässt beide
API-Cookies ablaufen. Eine Anfrage mit fremdem oder fehlendem Origin darf
weder einen Token sperren noch Cookies löschen. Die API arbeitet auch bei
abgelaufenem Access-Token. Bereits ausgestellte Access-Tokens bleiben bis zu
ihrem Ablauf gültig. Andere Sitzungen bleiben angemeldet.

## P04a – Passwortbestätigung

Die Passwortbestätigung verlangt den erlaubten Origin und einen gültigen,
zweckgebundenen Reset-Token für ein aktives Konto. Die Zeilensperre verhindert
die parallele Verwendung desselben Links. Ein geändertes Passwort oder eine
geänderte E-Mail-Adresse macht den Link ungültig. Unterschiede in den
Antwortzeiten beim Anfordern einer Mail bleiben möglich. Der Widerruf
bestehender API-Sitzungen nach Passwortwechsel wurde in P08b umgesetzt.

## P04b – Reset-Anfrage

Gültige Adressen erhalten unabhängig vom Konto und von Redis-Fehlern dieselbe
öffentliche Antwort. Nur für zulässige Konten wird ein Auftrag eingereiht.
Dadurch sind Unterschiede in der Antwortzeit möglich. Der Worker prüft Konto
und Token vor dem Versand. Der Jobtitel und die protokollierten Versandfehler
enthalten keine Mailadresse, keinen Token und keine SMTP-Antwort. Lokale
Console-Mails und Zugriffslogs mit Reset-Pfaden bleiben vertraulich.

## P08b – Sitzungen und lokale Abgabe

`CHECK_REVOKE_TOKEN` aktiviert den Abgleich mit dem aktuellen Passwortstand.
Die Cookie-Authentifizierung und der Refresh-Aufruf nutzen dafür die bestehende
Benutzerprüfung von SimpleJWT. Nach einer Passwortänderung werden beide zuvor
ausgestellten Tokenarten abgelehnt. Beim Einspielen von P08b ist für bestehende
API-Sitzungen einmal eine erneute Anmeldung erforderlich.
[SimpleJWT-Einstellungen](https://django-rest-framework-simplejwt.readthedocs.io/en/stable/settings.html#check-revoke-token) · [OWASP Passwort-Reset](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html#user-resets-password)

Der Codeabgleich umfasste die Origin-Prüfung der API-POSTs, die getrennte
Admin-CSRF-Prüfung, Cookie-Attribute, die Allowlist für HLS und die Trennung
der privaten Ablage vom öffentlichen Medienverzeichnis. P08a prüfte den
Dateizugriff zusätzlich über Nginx. Die Kursvorgabe zur Rückgabe des
Aktivierungstokens und der Verzicht auf Rate Limits bleiben Grenzen der Abgabe.

`manage.py check --deploy` meldete im lokalen HTTP-Profil vier Hinweise
(`security.W004`, `security.W008`, `security.W012`, `security.W016`) zu HSTS,
HTTPS-Weiterleitung und Secure-Cookies für Django-Session und CSRF. Der
reguläre Systemcheck war sauber. Für öffentlichen Betrieb wäre eine separate
HTTPS-Konfiguration erforderlich. [Django Deployment Checklist](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/)
