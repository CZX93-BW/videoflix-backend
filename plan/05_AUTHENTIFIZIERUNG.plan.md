# Authentifizierung und Sicherheit

[Planungsübersicht](00_START.plan.md)

## JWT und Cookies

DRF SimpleJWT mit Blacklist-App. Authentifizierung geschützter API-Endpunkte über `access_token` aus dem HttpOnly-Cookie. `refresh_token` ausschließlich für Logout und Refresh. Access 30 Minuten, Refresh sieben Tage. Das Frontend erneuert den Access-Token alle 20 Minuten. Kein Token aus LocalStorage oder Authorization-Header als Ersatz für die Cookie-Authentifizierung.

Vorgeschlagene Cookie-Einstellungen: host-only, `Path=/api/`, `SameSite=Lax`, HttpOnly; `Secure` bei HTTPS, lokal auf HTTP deaktiviert. Ablaufzeit passend zum jeweiligen JWT. Löschung mit identischem Pfad und Domain. Beide Anwendungen verwenden `127.0.0.1`, unterschiedliche Ports sind zulässig; nicht mit `localhost` mischen. Die Admin-Session bleibt getrennt.

Logout sperrt den Refresh-Token und löscht beide Cookies. SimpleJWT-Blacklist sperrt nicht automatisch bereits ausgestellte Access-Tokens. Ein kopierter Access-Token kann bis zum Ablauf gültig bleiben, sofern keine zusätzliche Widerrufslogik eingeführt wird. Ob sofortiger Widerruf bzw. Widerruf aller Sessions nach Passwort-Reset nötig ist, bleibt als Detailentscheidung offen; keine Behauptung vollständiger serverseitiger Invalidierung.

## Accountaktivierung und Passwort-Reset

Separate Token-Zwecke; Aktivierungslink 24 Stunden, Reset-Link eine Stunde. UID ist Base64-kodiert und kein Geheimnis. Aktivierung muss den inaktiven Zustand in die Prüfung einbeziehen; Reset muss nach Passwortänderung ungültig sein. Django-Tokenmechanismen mit getrennten Schlüsselsalzen und unabhängigen Zeitgrenzen sind der vorgesehene Ansatz. Die jeweilige einmalige Verwendung auch bei parallelen Requests durch transaktionale Prüfung absichern. Passwortvalidatoren mit Mindestlänge acht; keine Klartextspeicherung. Der Registrierungs-Response enthält gemäß Vertrag den Aktivierungstoken; damit bleibt die E-Mail-Verifizierung umgehbar. Dies wird bewusst als Abgaberisiko dokumentiert.

## CSRF / CORS

Das Frontend verwendet Credential-Requests, sendet aber keinen CSRF-Header. Vorgesehen ist eine serverseitige Prüfung des exakten, konfigurierten Origin für zustandsändernde API-Anfragen, auch Login/Registrierung/Refresh/Logout/Reset. Fehlende, fremde oder `null`-Origins ablehnen; ein möglicher gleichwertiger Referer-Fallback ist noch zu spezifizieren. CORS nur für explizit erlaubte Frontend-Origins mit Credentials, kein Wildcard-Origin. CORS allein verhindert CSRF nicht. OPTIONS-Preflights separat behandeln; Django-Admin behält seinen normalen CSRF-Schutz.

Die vorgeschriebene GET-Aktivierung ändert einen Zustand; sie kann nicht wie die übrigen POST-Endpunkte behandelt werden. Der einmalige zweckgebundene Token ist die zentrale Schutzvoraussetzung. Eine zusätzliche Origin-Prüfung für die Aktivierungs-API ist zu testen, ohne den E-Mail-Link-Flow zu brechen. Postman-Requests müssen die gleichen Origin-Regeln erfüllen.

## Weitere Schutzmaßnahmen

- Generische Auth-Fehler, gleicher Reset-Response für bekannte/unbekannte Adressen; Timing-Unterschiede prüfen.
- Keine Rate Limits laut Kursvertrag; Brute-Force-/Mail-Spam-Risiko dokumentieren, keine stillen API-Abweichungen.
- Passwörter, Tokens, SMTP-Zugangsdaten und private E-Mail-Inhalte nicht loggen.
- Geschützte Mediendateien nicht über Nginx `/media/` erreichbar; Schutz vor Traversal und unzulässigen Auflösungen.
- Private Streaming-Responses nicht durch gemeinsam genutzte HTTP-Caches öffentlich speichern lassen.
- `SECRET_KEY` und Zugangsdaten lokal erzeugen; keine echten Schlüssel in Beispielen.

Referenzen: [Django Auth](https://docs.djangoproject.com/en/5.2/topics/auth/default/), [Django Settings](https://docs.djangoproject.com/en/5.2/ref/settings/), [SimpleJWT](https://django-rest-framework-simplejwt.readthedocs.io/en/stable/).

## Umsetzung in P02c

Die DRF-Berechtigung `TrustedOrigin` nutzt `CORS_ALLOWED_ORIGINS` als Liste
exakt erlaubter Origins. Fehlende und `null`-Origins werden abgelehnt. Auf einen
Referer-Fallback wird verzichtet. Der Schutz greift zunächst beim
Registrierungs-POST und wird in P03 und P04 wiederverwendet.

## Login in P03a

Eine Suche über `Lower(email)` entspricht der vorhandenen Eindeutigkeitsregel.
Der Login akzeptiert nur aktive Konten mit gültigem Passwort. Die
Passwortprüfung verwendet Djangos Hashing. Für unbekannte Adressen wird ebenfalls
ein Passwort-Hash berechnet. Der Django-Admin verwendet weiterhin den internen
Benutzernamen.

Nach der Passwortprüfung stellt SimpleJWT das Tokenpaar aus. Beide Cookies sind
host-only, HttpOnly und SameSite=Lax mit Pfad `/api/`. Die Lebensdauer stammt
aus dem jeweiligen Token. `AUTH_COOKIE_SECURE` ist für lokales HTTP standardmäßig
deaktiviert und wird bei HTTPS aktiviert. Refresh, Logout und Prüfung des
Access-Cookies folgen in den nächsten Teilpaketen.

## Refresh und Access-Cookie in P03b

Beim Refresh prüft SimpleJWT Signatur, Typ, Ablauf, Blacklist und den aktuellen
Kontostatus. Der POST nutzt den gleichen Origin-Schutz wie der Login. Ein
abgelaufener Access-Cookie verhindert die Erneuerung nicht. Der bisherige
Refresh-Cookie behält seine Laufzeit von sieben Tagen.

Die DRF-Standardauthentifizierung nutzt den Access-Cookie. Der Authenticator
übernimmt die Token- und Kontoprüfung von SimpleJWT. Öffentliche Endpunkte
legen weiter eigene Berechtigungen fest. Die geschützte Route im Test existiert
ausschließlich in der Test-URL-Konfiguration und nutzt die später für Video
vorgesehene Standardauthentifizierung.

## Logout in P03c

Der Logout nutzt den bestehenden Origin-Schutz. SimpleJWT sperrt den im
Refresh-Cookie übermittelten gültigen Token. Beide Cookies laufen mit
`Max-Age=0` und demselben Pfad sowie denselben Cookie-Attributen wie beim
Login ab. Das gilt auch bei fehlendem oder ungültigem Refresh. Andere
Refresh-Tokens desselben Kontos bleiben gültig. Bereits ausgestellte
Access-Tokens laufen mit ihrer regulären Frist ab.

## Passwortbestätigung in P04a

Der Django-Generator verwendet einen eigenen Salt für API-Reset-Links und
`PASSWORD_RESET_TIMEOUT=3600`. Der Token hängt unter anderem am Passwort-Hash und
an der E-Mail-Adresse. Eine Transaktion mit Zeilensperre hält Tokenprüfung,
Passwortvalidierung und Speichern zusammen. Bei gleichzeitigen Anfragen kann nur
ein Passwortwechsel gelingen. Aktivierung und Passwortbestätigung teilen die
UID-Auflösung, verwenden aber getrennte Tokens und Laufzeiten. Die Behandlung
bereits ausgestellter JWTs bei Passwort-Reset bleibt als eigene Entscheidung offen.

## Reset-Anfrage in P04b

Die Reset-Anfrage prüft Eingabe und Origin. Login und Reset verwenden dieselbe
E-Mail-Suche. Für jede gültige E-Mail-Adresse liefert der Endpunkt dieselbe
200-Antwort. Die Queue erhält den beim Anfordern erzeugten Token für das
zulässige Konto. Die bekannten Unterschiede in der Verarbeitungszeit bleiben
als Prüfpunkte in der Sicherheitsdokumentation.
