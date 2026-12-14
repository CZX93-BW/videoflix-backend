# API-Vertrag

[Planungsübersicht](00_START.plan.md)

Basis: `http://127.0.0.1:8000/api/`. JSON für die Authentifizierungsendpunkte und Videoliste; binäre bzw. textbasierte Dateiantworten für HLS. Keine dokumentierten Rate Limits. Alle öffentlichen API-POSTs benötigen ein kompatibles Origin-Schutzkonzept, siehe [Authentifizierung](05_AUTHENTIFIZIERUNG.plan.md).

## Endpunkte

| ID | Methode | Pfad | Zugriff | Dokumentierte Statuscodes |
| --- | --- | --- | --- | --- |
| API-01 | POST | `/api/register/` | Öffentlich | 201 |
| API-02 | GET | `/api/activate/<uidb64>/<token>/` | Öffentlich | 200, 400 |
| API-03 | POST | `/api/login/` | Öffentlich | 200 |
| API-04 | POST | `/api/logout/` | Refresh-Cookie | 200, 400 (fehlt) |
| API-05 | POST | `/api/token/refresh/` | Refresh-Cookie | 200, 400 (fehlt), 401 (ungültig) |
| API-06 | POST | `/api/password_reset/` | Öffentlich | 200 |
| API-07 | POST | `/api/password_confirm/<uidb64>/<token>/` | Öffentlich | 200 |
| API-08 | GET | `/api/video/` | Access-Cookie | 200, 401, 500 |
| API-09 | GET | `/api/video/<int:movie_id>/<str:resolution>/index.m3u8` | Access-Cookie | 200, 404 |
| API-10 | GET | `/api/video/<int:movie_id>/<str:resolution>/<str:segment>/` | Access-Cookie | 200, 404 |

## API-01 – Register

Request:
```json
{"email":"user@example.com","password":"securepassword","confirmed_password":"securepassword"}
```
Response 201:
```json
{"user":{"id":1,"email":"user@example.com"},"token":"activation_token"}
```
Inaktiver Account, Aktivierungsmail in Queue. `token` enthält den dokumentierten Aktivierungstoken, keinen JWT. Das Sicherheitsrisiko dieser expliziten Vorgabe bleibt offen. Registrierung setzt keine Authentifizierungscookies. P02c prüft den Origin gegen
`CORS_ALLOWED_ORIGINS`. Fehlende oder verbotene Origins liefern 403. Ungültige
JSON-Eingaben und Duplikate liefern 400 mit `{"detail":"Invalid registration data."}`.
Fällt Redis beim Enqueue aus, antwortet der Endpunkt mit 503 und
`{"detail":"Activation email could not be queued."}`. Das inaktive Konto bleibt
zur Wiederaufnahme durch den Admin erhalten.

## API-02 – Activate

GET ohne Body. Base64-UID und Aktivierungstoken aus URL. Bei Erfolg:
```json
{"message":"Account successfully activated."}
```
Ungültige, abgelaufene und bereits verwendete Links: 400 mit allgemeiner Meldung.

## API-03 – Login

Request:
```json
{"email":"user@example.com","password":"securepassword"}
```
Response 200 und Set-Cookie für `access_token`, `refresh_token`:
```json
{"detail":"Login successful","user":{"id":1,"username":"user@example.com"}}
```
Das JSON-Feld `username` enthält die E-Mail gemäß Dokumentation, nicht den internen Username.
Beide JWTs stehen ausschließlich in den Cookies. P03a verwendet denselben
Origin-Schutz wie die Registrierung. Falsche oder ungültige Anmeldedaten und
inaktive Konten liefern 401 mit `{"detail":"Invalid email or password."}`.
Ein verbotener Origin liefert 403 vor der Passwortprüfung.

## API-04 – Logout

Kein Body erforderlich. Refresh-Cookie sperren, beide Cookies löschen. Response 200:
```json
{"detail":"Logout successful! All tokens will be deleted. Refresh token is now invalid."}
```
Ein erlaubter Origin ist wie beim Login erforderlich. Bei fehlendem oder leerem
Refresh-Cookie liefert der Logout 400 mit `{"detail":"Refresh token missing."}`.
Ungültige, abgelaufene oder bereits gesperrte Refresh-Tokens liefern 400 mit
`{"detail":"Invalid or expired refresh token."}`. Beide Cookies werden auch in
diesen Fällen gelöscht. Ein verbotener Origin liefert 403 vor Sperrung und
Cookie-Löschung. Ein abgelaufener Access-Cookie blockiert den Logout nicht.

## API-05 – Refresh

Kein Body erforderlich. Gültiger Refresh-Cookie erzeugt neuen Access-Cookie. Response 200:
```json
{"detail":"Token refreshed","access":"new_access_token"}
```
Ein erlaubter Origin ist wie beim Login erforderlich. Der Refresh wird ausschließlich
aus `refresh_token` gelesen. Ein fehlender oder leerer Cookie liefert 400. Ein
ungültiger, abgelaufener oder gesperrter Token sowie ein gelöschtes oder inaktives
Konto liefern 401. Der Refresh-Token und seine ursprüngliche Laufzeit bleiben erhalten.
Der neue Access-Token steht zusätzlich im JSON-Feld `access`, wie im Kursvertrag
vorgegeben. Die Antworten erhalten `Cache-Control: no-store`.

## API-06 – Password reset

Request:
```json
{"email":"user@example.com"}
```
Response 200 für gültige E-Mail-Eingabe, unabhängig von Account-Existenz:
```json
{"detail":"An email has been sent to reset your password."}
```
Nur aktive Konten mit verwendbarem Passwort erhalten einen Versandjob. Bei
ungültiger Eingabe liefert der Endpunkt 400 mit `{"detail":"Invalid email address."}`,
bei verbotenem Origin 403. Für alle gültigen Adressen bleibt die 200-Antwort
gleich, auch wenn ein Job nicht in die Queue gestellt werden kann. Die Antwort
enthält weder den Token noch Angaben zum Konto und bestätigt keine Zustellung.

## API-07 – Password confirm

Request:
```json
{"new_password":"newsecurepassword","confirm_password":"newsecurepassword"}
```
Response 200:
```json
{"detail":"Your Password has been successfully reset."}
```
Ein erlaubter Origin ist wie beim Login erforderlich. UID und Token bezeichnen
ein aktives Konto mit verwendbarem Passwort. Der Reset-Token ist eine Stunde
gültig. Die Passwortfelder müssen übereinstimmen und das neue Passwort muss die
Django-Validatoren erfüllen. Ein Fehler im Link oder in der Eingabe liefert
400 mit `{"detail":"Invalid reset link or password."}`. Ein verbotener Origin
liefert 403. Nach Erfolg ist der Link ungültig. Die Antwort setzt keine Cookies
und erhält `Cache-Control: no-store`.

## API-08 – Video list

GET ohne Body. Response 200 (Beispieldaten, neuestes Video zuerst):
```json
[
  {"id":2,"created_at":"2023-01-02T12:00:00Z","title":"Another Movie","description":"Another Description","thumbnail_url":"http://127.0.0.1:8000/media/thumbnails/2.jpg","category":"Romance"},
  {"id":1,"created_at":"2023-01-01T12:00:00Z","title":"Movie Title","description":"Movie Description","thumbnail_url":"http://127.0.0.1:8000/media/thumbnails/1.jpg","category":"Drama"}
]
```
Das Kursfrontend verarbeitet ein JSON-Array ohne Pagination. Leere Listen
werden als `[]` ausgegeben. Die Liste enthält nur Ready-Videos, neueste zuerst.
Bei gleichem Zeitstempel entscheidet die höhere ID. Die Kategorie steht als
Name in der Antwort, die Thumbnail-URL wird mit dem Host der Anfrage gebildet.
Ohne gültigen Access-Cookie liefert der Endpunkt 401. Ein Datenbankfehler beim
Laden des Katalogs liefert 500 mit einer allgemeinen JSON-Meldung.

## API-09 – Playlist

GET ohne Body. Response 200, `Content-Type: application/vnd.apple.mpegurl`. Pro gewählter Auflösung eine Media-Playlist (in der Kursdoku als Master-Playlist bezeichnet). Beispiel:
```text
#EXTM3U
#EXT-X-VERSION:3
#EXT-X-TARGETDURATION:6
#EXT-X-MEDIA-SEQUENCE:0
#EXT-X-PLAYLIST-TYPE:VOD
#EXTINF:6.000,
000.ts/
#EXT-X-ENDLIST
```
Segment-URI mit Slash entspricht API-10. Die Playlist selbst hat keinen abschließenden Slash. Der FFmpeg-Output wird bei der Erstellung oder Auslieferung kontrolliert angepasst; keine beliebigen externen URIs zulassen.

## API-10 – Segment

GET ohne Body, Response 200 mit `Content-Type: video/MP2T` und binärem MPEG-TS-Inhalt. Nicht vorhandene Videos, Segmente oder ungültige Auflösungen: 404. Dateinamen strikt validieren; keine Pfade aus Benutzereingaben direkt öffnen.

## Ergänzende Fehlerfälle (Vorschläge zur Freigabe)

| Fall | Vorgeschlagene Antwort |
| --- | --- |
| Ungültige Registrierung / Passwort-Confirm / Reset-Eingabe | 400, JSON mit allgemeinem `detail` |
| Login ungültig oder inaktiv | 401, einheitliche Meldung |
| Nicht authentifizierte Playlist / Segment | 401 vor Dateizugriff |
| Verbotener Origin | 403, JSON |
| Unerwarteter Serverfehler | 500, keine internen Details |

Bei der Registrierung und dem Passwort-Reset dürfen Fehler keine zusätzlichen Hinweise auf vorhandene Konten geben. Die dokumentierte 201-Antwort bei erfolgreicher Registrierung und Fehler bei bereits verwendeter E-Mail erlauben dennoch Rückschlüsse; vollständiger Enumeration-Schutz ist ohne Vertragsänderung nicht erreichbar. Die Beispiel-Sortierung der DA-Doku wurde entsprechend der Checkliste korrigiert.
