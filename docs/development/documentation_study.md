# Dokumentationsarbeit

[Planungsübersicht](../../plan/00_START.plan.md)

## Vorbereitete Themen

| Quelle | Zu erarbeitende Punkte | Praxisnachweis |
| --- | --- | --- |
| [Django E-Mail](https://docs.djangoproject.com/en/5.2/topics/email/) | Backend-Auswahl, TLS, Multipart, Fehler | Text/HTML-Mail und SMTP-Integration |
| [Django Auth](https://docs.djangoproject.com/en/5.2/topics/auth/default/) | Benutzer, Token, Passwortvalidierung | Aktivierung und Reset |
| [FFmpeg HLS](https://ffmpeg.org/ffmpeg-formats.html#hls-2) | HLS VOD, Segmentnamen, Keyframes, Playlist | Drei funktionierende Auflösungen |
| [FFmpeg Filters](https://ffmpeg.org/ffmpeg-filters.html) | Scale, Seitenverhältnis, Thumbnail | Geprüfte Abmessungen und JPEG |
| [FFprobe](https://ffmpeg.org/ffprobe.html) | Streamdaten, Dauer, Format | Validierung einer MP4-Datei |
| [RQ Retry](https://python-rq.org/docs/exceptions/) | Wiederholungen, Scheduler, Fehler | Testjob mit Retry und Fehlerstatus |
| [Django RQ](https://github.com/rq/django-rq) | Worker, Queue, Admin | Echter Worker verarbeitet Job |

Erster dokumentationsbasierter Befund: RQ benötigt bei verzögerten Retries einen Worker mit Scheduler; die DA-Vorlage startet keinen solchen Scheduler. FFmpeg schneidet HLS an geeigneten Keyframes, daher ist eine sechssekündige Zieldauer keine Garantie für exakt sechs Sekunden pro Segment. Diese Punkte sind vor der Implementierung weiter praktisch zu überprüfen.

Eigene Lernnotizen, Befehle und beobachtete Ergebnisse werden während der entsprechenden Pakete ergänzt. Die Liste ist keine Bestätigung, dass alle Dokumentationen vollständig durchgearbeitet wurden.

## 10.12.2026 – Aktivierungslinks

[Django Signing](https://docs.djangoproject.com/en/5.2/topics/signing/) beschreibt
zweckgetrennte Signaturen durch salt und zeitlich begrenzte Links mit max_age.
P02a verwendet diese Funktionen für die Grenze von 24 Stunden. Signierte Inhalte
sind gegen Änderungen geschützt, aber nicht verschlüsselt.

[select_for_update](https://docs.djangoproject.com/en/5.2/ref/models/querysets/#select-for-update)
hält die Accountzeile bis zum Transaktionsende gesperrt. Der Paralleltest verwendet
TransactionTestCase und zwei unabhängige PostgreSQL-Verbindungen. Die beiden
gleichzeitig gestarteten Requests liefern einmal 200 und einmal 400.

## 11.12.2026 – Aktivierungsmail und Worker

[Django Sending Email](https://docs.djangoproject.com/en/5.2/topics/email/):
EmailMultiAlternatives verbindet einen Textkörper mit einer HTML-Alternative.
Django-Templates maskieren variable HTML-Inhalte. Das Logo ist ein MIMEImage
mit Content-ID; der äußere MIME-Typ ist multipart/related.

[RQ Retries](https://python-rq.org/docs/exceptions/) und der installierte
RQ-3.0.1-Code: Ein zurückgegebener Retry(max=3) wird durch den Worker unmittelbar
wiederholt und endet nach Ausschöpfung in Failed. Deshalb wird Retry nur für
vorübergehende SMTP-Fehler zurückgegeben. Dauerhafte Fehler werden ausgelöst.
Die Worker-Tests verwenden echte Prozesse und Redis; SMTP-Fehler werden gezielt
an der Versandgrenze simuliert, die Erfolgsmail geht an LocMem.

Der installierte django-rq-4.2.0-Code bestätigt: Bei COMMIT_MODE=on_db_commit
registriert enqueue_call einen Django-on_commit-Callback. Dieser wird bei
Rollback verworfen. Die Tests prüfen dieses Verhalten mit PostgreSQL.

## 11.12.2026 – JWT-Cookies beim Login

[SimpleJWT: Creating tokens manually](https://django-rest-framework-simplejwt.readthedocs.io/en/stable/creating_tokens_manually.html)
beschreibt die manuelle Ausstellung über `RefreshToken.for_user`. Weil der Aufruf
das Konto nicht selbst auf Aktivität prüft, erfolgt diese Prüfung bereits beim
E-Mail-Login. Der Refresh wird durch die vorhandene Blacklist-App als
`OutstandingToken` erfasst. [Django: Request and response objects](https://docs.djangoproject.com/en/5.2/ref/request-response/#django.http.HttpResponse.set_cookie)
dokumentiert die Attribute für Pfad, Laufzeit, HttpOnly, SameSite und Secure.

Das Kursfrontend sendet E-Mail und Passwort als JSON mit `credentials: include`
und entscheidet anhand des HTTP-Status über die Weiterleitung. Der Test prüft
Response und Cookies direkt. Die Weiterleitung im Browser wird geprüft, sobald
die dazugehörigen APIs verfügbar sind.

## 11.12.2026 – Refresh und Blacklist

Die [SimpleJWT-Blacklist](https://django-rest-framework-simplejwt.readthedocs.io/en/stable/blacklist_app.html)
wird schon bei der Validierung eines Refresh-Tokens geprüft. Der installierte
SimpleJWT-Code stellt über `JWTAuthentication.get_user` sicher, dass das Konto
weiterhin existiert und aktiv ist. Derselbe Kontocheck greift für gültig
signierte Access-Tokens.

`doRefresh` in `pages/video_list/video_list.js` sendet einen POST ohne Body
mit `credentials: include`. Das Frontend verwendet die Cookies. Der Access-Wert
im JSON bleibt aus Vertragsgründen enthalten.

## 12.12.2026 – Logout und Cookie-Ablauf

SimpleJWT stellt `RefreshToken.blacklist()` für die Sperrung eines
Refresh-Tokens bereit. Die Tests prüfen, dass der gesperrte Token keinen
neuen Access-Token mehr erzeugt. [SimpleJWT: Blacklist app](https://django-rest-framework-simplejwt.readthedocs.io/en/stable/blacklist_app.html)

Der Logout verwendet dieselbe Cookie-Funktion wie Login und Refresh.
`Max-Age=0` lässt den Cookie ablaufen und die Funktion übernimmt Pfad,
HttpOnly, SameSite und Secure aus der bestehenden Cookie-Konfiguration.
[Django: HttpResponse.set_cookie](https://docs.djangoproject.com/en/5.2/ref/request-response/#django.http.HttpResponse.set_cookie)

## 12.12.2026 – Reset-Token und Passwortvalidierung

Der Django-Generator bindet den Token an Kontodaten einschließlich
Passwort-Hash, E-Mail und Zeitstempel. Ein separater Salt grenzt die API-Links
vom Standardgenerator ab. Die Laufzeit ist im
[Setting PASSWORD_RESET_TIMEOUT](https://docs.djangoproject.com/en/5.2/ref/settings/#password-reset-timeout)
auf eine Stunde gesetzt. Das Limit für Aktivierungslinks bleibt separat.

Beim Passwortwechsel wird `validate_password` mit dem konkreten Konto
aufgerufen, damit auch die Ähnlichkeit zum Konto geprüft wird.
[Django: Password validation](https://docs.djangoproject.com/en/5.2/topics/auth/passwords/#password-validation)

## 12.12.2026 – Reset-Mail

Django rendert die Text- und HTML-Vorlagen. Beide Account-Mails verwenden die
gleiche Multipart-Funktion mit eingebettetem Kurslogo.
[Django: Sending email](https://docs.djangoproject.com/en/5.2/topics/email/#sending-multiple-content-versions)

Der Reset-Job verwendet den bei der Anfrage ausgestellten Token. Ein erneuter
Kontocheck verhindert den Versand alter Links nach Passwort- oder E-Mail-Änderung.
Die SMTP-Fehlerbehandlung wird mit der Aktivierungsmail geteilt.

## 14.12.2026 – Dateispeicher und FFprobe

Django speichert mit `FileField` den Dateipfad relativ zum Storage. Die
Quelle und das Thumbnail nutzen eigene Pfadfunktionen. Die ID für die
Pfadbildung steht nach dem ersten Speichern des Datensatzes zur Verfügung.
[Django FileField](https://docs.djangoproject.com/en/5.2/ref/models/fields/#filefield)

FFprobe gibt ausgewählte Metadaten als JSON aus. `V:0` wählt die erste
Videospur ohne eingebettetes Titelbild, `rotation` beschreibt die Ausrichtung
der Spur. Die Containerliste allein unterscheidet MP4 und QuickTime nicht.
Die Formatkennung `major_brand` ergänzt diese Prüfung.
[FFprobe](https://ffmpeg.org/ffprobe.html)

## 14.12.2026 – Upload im Admin

Das Admin-Formular prüft die Datei vor dem Speichern. `save_model` speichert
zuerst das Video, damit die anschließende Dateiablage dessen Datenbank-ID
verwenden kann. Die Quelle hat keinen öffentlichen Link im Formular.
[Django ModelAdmin](https://docs.djangoproject.com/en/5.2/ref/contrib/admin/#django.contrib.admin.ModelAdmin.save_model)

## 14.12.2026 – HLS und Thumbnail

Der HLS-Muxer schneidet an einem Keyframe nach der Zielzeit. Ein erzwungener
Keyframe alle sechs Sekunden hält die Varianten auf ähnlichen Segmentgrenzen.
Der VOD-Modus enthält sämtliche Segmente. Der Scale-Filter bestimmt die
gerade Breite aus der Zielhöhe und verwendet quadratische Pixel.
[FFmpeg HLS](https://ffmpeg.org/ffmpeg-formats.html#hls-2) · [FFmpeg Keyframes](https://ffmpeg.org/ffmpeg.html#Advanced-Video-options) · [FFmpeg Scale](https://ffmpeg.org/ffmpeg-filters.html#scale)

FFprobe prüft die Originaldatei vor dem Start. FFmpeg legt H.264 und bei
vorhandener Tonspur AAC als MPEG-TS ab. Für das JPEG wird ungefähr bei zehn
Prozent der Laufzeit ein Bild gewählt. Die Wiedergabe der Testvarianten wurde
durch vollständiges Dekodieren mit FFmpeg geprüft.

## 14.12.2026 – Videoaufträge in RQ

`transaction.on_commit` startet das Einreihen erst nach dem erfolgreichen
Speichern der Videozeile. Jeder Auftrag führt die Kennung der Verarbeitung mit
und ändert nur den Status dieser Runde. RQ 3.0.1 kann einen zurückgegebenen
`Retry` unmittelbar erneut einreihen. Beim letzten Fehler wird eine Exception
ausgelöst, damit sowohl der Videostatus als auch der RQ-Auftrag auf Failed gehen.
[Django on_commit](https://docs.djangoproject.com/en/5.2/topics/db/transactions/#performing-actions-after-commit) · [RQ Results](https://python-rq.org/docs/results/) · [RQ Exceptions](https://python-rq.org/docs/exceptions/)

## 14.12.2026 – Admin-Aktion und Dateibereinigung

Django filtert Admin-Aktionen nach Berechtigungen. Die Wiederholung erfordert
die Änderungsberechtigung. Der Einzel-Löschvorgang erfasst die Video-ID, bevor
Django den Datensatz löscht. `transaction.on_commit` reiht die Dateibereinigung
nach dem Commit ein. Ein Rollback verwirft den Callback.
[Django Admin Actions](https://docs.djangoproject.com/en/5.2/ref/contrib/admin/actions/#setting-permissions-for-actions) · [Django on_commit](https://docs.djangoproject.com/en/5.2/topics/db/transactions/#performing-actions-after-commit)

## 14.12.2026 – Videoliste im Kursfrontend

Das Kursfrontend ruft `GET /api/video/` mit Browser-Cookies auf. Das Dashboard
verarbeitet das Ergebnis als Array, gruppiert nach Kategorienamen und verwendet
die absolute Thumbnail-URL direkt. Die Listenansicht nutzt die vorhandene
Access-Cookie-Authentifizierung und lädt die Kategorien gemeinsam mit den Videos.
[Kursfrontend an Revision eec23e0](https://github.com/Developer-Akademie-Backendkurs/project.Videoflix/tree/eec23e014aabefacb22c02dbf1532aa3857ddd75) · [DRF Permissions](https://www.django-rest-framework.org/api-guide/permissions/)

## 14.12.2026 – Cache für die Videoliste

Django verwendet die vorhandene TTL für Nutzdaten. Der Generationsschlüssel
trennt Einträge vor und nach einem Commit. `get_or_set` initialisiert ihn mit
einer atomaren Anlage über Redis. Die Nutzdaten übernehmen den Schlüssel,
der vor der Datenbankabfrage gelesen wurde. Ein späterer Generationswechsel
macht die alte Liste für neue Anfragen unzugänglich.
[Django Cache API](https://docs.djangoproject.com/en/5.2/topics/cache/#the-low-level-cache-api) · [Django on_commit](https://docs.djangoproject.com/en/5.2/topics/db/transactions/#performing-actions-after-commit)
