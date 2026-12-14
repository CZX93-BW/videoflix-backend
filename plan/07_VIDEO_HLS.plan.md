# Videokonvertierung und HLS

[Planungsübersicht](00_START.plan.md)

## Upload und Dateistruktur

P05b prüft MP4-Format, Videospur, Dauer und sichtbare Höhe mit FFprobe.
Die Mindesthöhe beträgt 1080 Pixel nach Drehung. Andere Seitenverhältnisse,
ungerade Pixelmaße und Videos ohne Audio sind zulässig. Die Konvertierung
soll die Zielhöhen ohne Hochskalierung erzeugen.

Für die lokale Abgabe gelten 250 MiB pro Datei, fünf Minuten Videodauer und
15 Sekunden je FFprobe-Aufruf. Die Nginx-Grenze von 2G stammt aus der
Docker-Vorlage. Das Admin-Formular prüft die Datei vor dem Speichern
und zeigt FFprobe-Validierungsfehler am Upload-Feld an.

```text
protected_media/videos/<id>/original.mp4
protected_media/videos/<id>/480p/index.m3u8
protected_media/videos/<id>/480p/000.ts
protected_media/videos/<id>/720p/...
protected_media/videos/<id>/1080p/...
media/thumbnails/<id>.jpg
```

Geschützter Storage außerhalb von MEDIA_ROOT, auf `/app/protected_media` im bestehenden Bind-Mount. Temporäre Verarbeitung in privaten Arbeitsverzeichnissen, keine Pfade aus Originaldateinamen übernehmen. Ein Upload wird erst nach erfolgreicher Validierung gespeichert.
P06b reiht nach DB-Commit einen RQ-Job ein. Der Worker nimmt eine Pending-Quelle
einmalig in Arbeit und schreibt die Ausgaben in sein Arbeitsverzeichnis. Beim
Veröffentlichen prüft er die Verarbeitungskennung unter Datenbanksperre. Erst
nach dem Verschieben der drei HLS-Verzeichnisse und des JPEG setzt er Ready.
Der Admin sperrt das Löschen, solange ein Video den Status Processing hat.

## Konvertierung

| Eigenschaft | Festlegung |
| --- | --- |
| Video | H.264 / libx264 |
| Audio | AAC, wenn Audiostream vorhanden |
| Zielhöhen | 480, 720, 1080 Pixel |
| Skalierung | Seitenverhältnis beibehalten, gerade Maße |
| Segmentdauer | Ziel 6 Sekunden, Keyframes passend setzen |
| Segmenttyp | MPEG-TS |
| Playlist | VOD, index.m3u8, alle Segmente, ENDLIST |
| Segmentnamen | `%03d.ts`, also 000.ts, 001.ts, auch längere Ziffernfolgen |
| Thumbnail | JPEG bei 10 % der Dauer |

P06a erzeugt die drei Auflösungen nacheinander. FFmpeg erhält eine
Argumentliste und liest nur lokale MP4-Dateien. Die erste Videospur wird
skaliert, die erste vorhandene Tonspur als AAC kodiert. Alle sechs Sekunden
wird ein Keyframe angefordert. Das hält die Segmentgrenzen der Auflösungen
möglichst nah beieinander. Dateinamen und referenzierte Segmente werden nach
dem Schreiben geprüft.

Clips bis zu einer Sekunde erhalten für HLS eine einsekündige Videospur mit
zehn Bildern pro Sekunde. Das vermeidet schwer erkennbare MPEG-TS-Segmente
mit sehr wenigen Bildern. Wenn die Thumbnail-Position kein Bild liefert, wird
das erste Bild verwendet. Pro Auflösung gelten 240 Sekunden, pro JPEG-Versuch
30 Sekunden. Zusammen mit der 15-Sekunden-Quellprüfung bleibt das Budget unter
dem vorgesehenen RQ-Timeout von 900 Sekunden. Teilresultate eines fehlgeschlagenen
Laufs werden aus dem Arbeitsverzeichnis entfernt.

## Ablauf und Fehlerfälle

- Pending -> Processing, Job besitzt eindeutige Verarbeitungsgeneration. Doppelte Jobs dürfen nicht parallel dieselben Zieldateien überschreiben.
- Quelle prüfen, drei Auflösungen und Thumbnail erzeugen. Das Manifest enthält nur erwartete lokale Segmentreferenzen. Für API-Segmentpfade `000.ts/` statt `000.ts` sicherstellen.
- Ergebnisse vor Veröffentlichung prüfen: alle Playlists und referenzierten Segmente vorhanden, MIME-Types stimmen, Ende markiert, Thumbnail vorhanden.
- Erst dann Ready setzen und Cache invalidieren. Bei Fehlern temporäre Artefakte entfernen; bis zur erfolgreichen Wiederholung nicht ausliefern.
- Beim Löschen im Admin entscheidet die Zeilensperre, ob der Worker den Auftrag schon beansprucht hat. Wird ein Pending-Datensatz zuerst gelöscht, überspringt ihn der Worker.
- Nach dem Commit entfernt der Bereinigungsauftrag das private Videoverzeichnis und die zugehörigen Vorschaudateien anhand der Video-ID. Fremde Videoverzeichnisse gehören nicht zum Auftrag.

## Streaming

JWT vor jedem Manifest- und Segmentzugriff prüfen. Nur Ready-Videos und Auflösungs-Allowlist. Dateiname ausschließlich numerische Segment-ID plus `.ts`; aufgelöster Pfad muss innerhalb des erlaubten Videoverzeichnisses liegen (auch Symlinks berücksichtigen). Dateien mittels Streaming-Response ausliefern. Manifest ohne abschließenden Slash, Segmente mit Slash. Kein direkter Zugriff über `/media/` oder ungeschützte URLs. HLS.js sendet Cookies mit; Wiedergabe, Auflösungswechsel, Seek und Vollbild im Browser prüfen.

## Dokumentation

- [FFmpeg HLS](https://ffmpeg.org/ffmpeg-formats.html#hls-2)
- [FFmpeg Filter](https://ffmpeg.org/ffmpeg-filters.html)
- [FFprobe](https://ffmpeg.org/ffprobe.html)

Lernaufgabe: Bedeutung von Scale, GOP/Keyframes, HLS-Segmentierung, VOD und Fehlercodes anhand eines kurzen synthetischen Testvideos erarbeiten. Keine nicht freigegebenen Filmdateien versionieren.
