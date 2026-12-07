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
