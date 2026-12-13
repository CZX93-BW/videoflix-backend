# E-Mail-Versand

[Planungsübersicht](00_START.plan.md)

## Versand und Konfiguration

Django Email Framework, HTML und Plain Text als Multipart-Nachricht. Aktivierungs- und Reset-Mail auf Englisch nach DA-Designvorlagen. Die Vorlage im Frontend besteht aus zwei PNG-Entwürfen und einer SVG-Logo-Datei unter `EmailTemplates_Backend/`; HTML wird selbst erstellt. Darstellung und Rechte an Assets vor Verwendung prüfen. Keine echten Zugangsdaten ins Repository.

| Umgebung | Backend |
| --- | --- |
| Automatisierte Tests | LocMem |
| Lokale Abnahme ohne Konto | Console |
| Tatsächlicher Versand | IONOS SMTP |

```dotenv
EMAIL_HOST=smtp.ionos.de
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
DEFAULT_FROM_EMAIL=
FRONTEND_BASE_URL=http://127.0.0.1:5500
```

Die vorhandenen Namen der DA-Umgebungsvariablen bleiben erhalten. Ein zusätzlicher `EMAIL_BACKEND`-Schalter wird für die Test- und Abnahmeumgebungen benötigt. Die tatsächliche IONOS-Adresse, Zugang und SMTP-Erreichbarkeit werden erst bei Einrichtung bestätigt. Console-Ausgaben enthalten Mailinhalte; nur lokal verwenden, nicht veröffentlichen.

## Ablauf

1. Account oder Reset-Anfrage validieren.
2. Nach DB-Commit Job in `default`-Queue stellen. Versandfehler dürfen keinen zweiten Account erzeugen.
3. Job baut die Frontend-URL mit korrekt kodierten Parametern auf und rendert beide Textvarianten.
4. Versand über das konfigurierte Django-Backend; temporäre Fehler begrenzt wiederholen.

Aktivierung: `/pages/auth/activate.html?uid=<uidb64>&token=<token>`.

Reset: `/pages/auth/confirm_password.html?uid=<uidb64>&token=<token>`.

Bei Aktivierung muss der per API zurückgegebene Token mit dem verschickten Token übereinstimmen. Bei Reset soll ein verspäteter Job keinen veralteten oder inzwischen ungültigen Link verschicken. Der Job erhält die Konto-ID und den ursprünglichen Token. RQ und Redis sind nur intern erreichbar. Eine 200-/201-Antwort bestätigt die Annahme der Anfrage, nicht eine SMTP-Zustellung.

## Lern- und Testpunkte

- [Django Sending Email](https://docs.djangoproject.com/en/5.2/topics/email/): SMTP-Backend, `EmailMultiAlternatives`, Einstellungen, Fehlerbehandlung.
- [Django RQ](https://github.com/rq/django-rq): Queue und Enqueue nach Commit.
- [IONOS Serverdaten](https://www.ionos.de/hilfe/e-mail/allgemeine-themen/serverinformationen-fuer-imap-pop3-und-smtp/): SMTP-Zugang beim Einrichten überprüfen.

Test: Empfänger, Betreff, HTML/Text, Link, Gültigkeit, allgemeine Antworten, fehlender Account ohne Mail, Versandfehler. Reale Testmail an eigenes Testpostfach, Darstellung am Desktop und bei schmaler Ansicht sowie kompletter Link-Flow. Lernnotizen in [documentation_study.md](../docs/development/documentation_study.md) ergänzen.

## Umsetzung in P02b

Aktivierungsdesign visuell geprüft. Die Mail enthält HTML, Plain Text und das
Kurslogo als eingebettetes PNG mit Content-ID. Quelle, Konvertierung und Lizenz
sind unter auth_app/assets/README.md dokumentiert. Ohne Vornamen lautet die
Anrede „Dear Videoflix user“. SMTP-Verbindungen haben 20 Sekunden Timeout.

Der Job erhält Account-ID und den ursprünglichen Token. Fehlende, aktive oder
inzwischen geänderte Accounts sowie ungültige oder abgelaufene Tokens führen
zu keinem Versand. Der generische Jobtitel enthält keine Adresse oder Tokens.
SMTP 4xx und Verbindungsfehler werden unmittelbar bis zu dreimal wiederholt;
permanente SMTP-Fehler werden ohne vertrauliche Serverantwort weitergegeben.
SMTP kann bei einer unterbrochenen Bestätigung doppelt zustellen; genau-einmaliger
Versand wird nicht zugesichert. Reale Mailclient-Darstellung und IONOS-Test bleiben
offen. Die Registrierung wird erst in P02c angebunden.

## Umsetzung in P04b

Die Reset-Mail verwendet die Text- und HTML-Ausgabe und das eingebettete Logo aus
der gemeinsamen Mail-Logik. Button und Position des Logos folgen dem Kursdesign.
Im Text steht eine Stunde, passend zur tatsächlichen Token-Laufzeit. Der Worker
prüft den Token erneut und überspringt abgelaufene oder inzwischen ungültige
Links. Der Link führt auf die Bestätigungsseite des Kursfrontends. Der Versand
über IONOS und die Darstellung im Mailclient folgen in P04c.

## Prüfung in P04c

Aktivierung und Passwort-Reset wurden zuerst mit dem Console-Backend im
Kursfrontend geprüft. Die echte Testmail kam anschließend über
`smtp.ionos.de:587` mit STARTTLS im IONOS-Postfach an. Aktivierung und Login
funktionierten auch mit dem IONOS-Testkonto. Der Login nach dem Reset wurde
bestätigt. Der Vergleich der Darstellung auf schmalen Geräten bleibt offen.
Details stehen im [Testprotokoll](../docs/development/test_results.md).
