# Videokonvertierung und HLS

[Planungsübersicht](00_START.plan.md)

## Upload und Dateistruktur

Verwaltung im Django Admin. MP4 mit gültigem Videostream und mindestens 1080p, geprüft über FFprobe und nicht allein anhand der Endung. Keine künstliche Hochskalierung. Vorschlag für die Definition: bei 16:9 mindestens 1920 × 1080; andere Seitenverhältnisse bei Umsetzung so prüfen, dass alle Zielhöhen ohne Upscaling erzeugbar sind. Rotation, ungerade Pixelmaße und Videos ohne Audio gesondert testen. Nginx erlaubt Uploads bis 2G; die zulässige Anwendungsgrenze und Laufzeitgrenze sind vor Freigabe der Upload-Validierung festzulegen.

```text
protected_media/videos/<id>/original.mp4
protected_media/videos/<id>/480p/index.m3u8
protected_media/videos/<id>/480p/000.ts
protected_media/videos/<id>/720p/...
protected_media/videos/<id>/1080p/...
media/thumbnails/<id>.jpg
```

Geschützter Storage außerhalb von MEDIA_ROOT, auf `/app/protected_media` im bestehenden Bind-Mount. Temporäre Verarbeitung in privaten Arbeitsverzeichnissen, keine Pfade aus Originaldateinamen übernehmen. Ein Upload wird erst nach erfolgreicher Validierung gespeichert und nach DB-Commit verarbeitet.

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

Die endgültigen FFmpeg-Argumente werden anhand der offiziellen Doku und realer Testdateien erarbeitet. Subprocess mit Argumentliste, ohne Shell; Rückgabecode, Timeout und begrenzte Fehlerausgabe prüfen. `hls_time` ist eine Zieldauer, tatsächliche Trennung hängt von Keyframes ab. Keine unabhängigen Segmente deklarieren, solange deren Eigenschaft nicht verifiziert ist.

## Ablauf und Fehlerfälle

- Pending -> Processing, Job besitzt eindeutige Verarbeitungsgeneration. Doppelte Jobs dürfen nicht parallel dieselben Zieldateien überschreiben.
- Quelle prüfen, drei Auflösungen und Thumbnail erzeugen. Das Manifest enthält nur erwartete lokale Segmentreferenzen. Für API-Segmentpfade `000.ts/` statt `000.ts` sicherstellen.
- Ergebnisse vor Veröffentlichung prüfen: alle Playlists und referenzierten Segmente vorhanden, MIME-Types stimmen, Ende markiert, Thumbnail vorhanden.
- Erst dann Ready setzen und Cache invalidieren. Bei Fehlern temporäre Artefakte entfernen; bis zur erfolgreichen Wiederholung nicht ausliefern.
- Beim Löschen nach DB-Commit Quelldatei, alle HLS-Ausgaben, Thumbnail und temporäre Dateien bereinigen. Race zwischen Löschen und Worker abfangen; keine fremden Pfade löschen. Ersatz eines vorhandenen Videos benötigt eine sichere Generationen-/Cleanup-Strategie, vor Umsetzung konkretisieren.

## Streaming

JWT vor jedem Manifest- und Segmentzugriff prüfen. Nur Ready-Videos und Auflösungs-Allowlist. Dateiname ausschließlich numerische Segment-ID plus `.ts`; aufgelöster Pfad muss innerhalb des erlaubten Videoverzeichnisses liegen (auch Symlinks berücksichtigen). Dateien mittels Streaming-Response ausliefern. Manifest ohne abschließenden Slash, Segmente mit Slash. Kein direkter Zugriff über `/media/` oder ungeschützte URLs. HLS.js sendet Cookies mit; Wiedergabe, Auflösungswechsel, Seek und Vollbild im Browser prüfen.

## Dokumentation

- [FFmpeg HLS](https://ffmpeg.org/ffmpeg-formats.html#hls-2)
- [FFmpeg Filter](https://ffmpeg.org/ffmpeg-filters.html)
- [FFprobe](https://ffmpeg.org/ffprobe.html)

Lernaufgabe: Bedeutung von Scale, GOP/Keyframes, HLS-Segmentierung, VOD und Fehlercodes anhand eines kurzen synthetischen Testvideos erarbeiten. Keine nicht freigegebenen Filmdateien versionieren.
