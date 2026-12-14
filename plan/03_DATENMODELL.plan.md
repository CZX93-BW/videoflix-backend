# Datenmodell

[Planungsübersicht](00_START.plan.md)

## User (auth_app)

Eigenes Modell auf Basis von `AbstractUser` ab der ersten Migration. `AUTH_USER_MODEL` vor der ersten Migration setzen.

| Feld | Zweck |
| --- | --- |
| id | Primärschlüssel |
| username | Interner eindeutiger Benutzername; nötig für Entrypoint und Admin |
| email | Eindeutige, normalisierte E-Mail für Login |
| password | Django-Passworthash |
| is_active | Bei Registrierung false; nach Aktivierung true |
| is_staff / is_superuser | Admin-Berechtigungen |
| date_joined / last_login | Django-Standardfelder |

E-Mail-Validierung und Datenbank-Constraint müssen Groß-/Kleinschreibung konsistent behandeln, auch bei paralleler Registrierung. Reguläre Benutzer erhalten intern einen eindeutigen Username; die konkrete Generierung ist Implementierungsdetail. Der Superuser-Manager muss `create_superuser(username=..., email=..., password=...)` unterstützen. Django-Admin-Login ist gesondert vom öffentlichen E-Mail-Login zu prüfen. Passwörter werden ausschließlich mit Django-Hashing gespeichert.

## Category (video_app)

| Feld | Typ |
| --- | --- |
| id | Primärschlüssel |
| name | Eindeutiger, nicht leerer Name |

## Video (video_app)

| Feld | Typ / Zweck |
| --- | --- |
| id | Primärschlüssel |
| category | ForeignKey auf Category |
| title | Nicht leerer Titel |
| description | Beschreibung |
| video_file | Geschützt gespeicherte MP4-Quelle |
| thumbnail | Öffentliches JPEG (erst nach Generierung vorhanden) |
| status | pending / processing / ready / failed |
| processing_id | UUID der aktuellen Verarbeitungsrunde, leer vor dem ersten Auftrag |
| created_at | Erstellungsdatum |
| updated_at | Änderungsdatum |

Relation Category 1:n Video; eine Kategorie pro Video. `PROTECT` verhindert das versehentliche Löschen belegter Kategorien. HLS-Pfade werden aus Video-ID und erlaubter Auflösung gebildet, nicht aus ungeprüften Request-Pfaden. Keine Segment-Modelle erforderlich. Die Verarbeitungskennung grenzt aktuelle und ältere Jobs ab. Fehlerdetails stehen im Worker-Protokoll.

## Zustände

```mermaid
stateDiagram-v2
  [*] --> pending
  pending --> processing
  processing --> ready
  processing --> pending: automatischer Wiederholungsversuch
  pending --> failed: Fehler beim Einreihen
  processing --> failed
  failed --> pending: erneute Verarbeitung
```

Nur Ready-Videos dürfen in der Liste erscheinen und über Streaming-Endpunkte ausgeliefert werden. Bei Fehlern bleiben keine teilweise veröffentlichten HLS-Dateien erreichbar. Die Standardreihenfolge ist `-created_at`, dann der absteigende Primärschlüssel bei gleichem Zeitstempel.

## Umsetzung in P05a

Die erste Migration legt Kategorien und Videometadaten an. Datenbankregeln
prüfen eindeutige und nicht leere Kategorienamen, nicht leere Videotitel und
zulässige Statuswerte. Der Anfangsstatus ist Pending. Die Felder für Videoquelle
und Thumbnail folgen zusammen mit den Speicherpfaden in P05b.

## Umsetzung in P05b

Die Quelldatei liegt im geschützten Speicher, das später erzeugte Thumbnail
im öffentlichen Medienspeicher. Beide Pfade verwenden die ID des gespeicherten
Videos. Bestehende Datensätze erhalten leere Dateifelder. Das Thumbnail ist
im Formular nicht bearbeitbar. Der Admin nimmt seit P05c beim Anlegen oder
beim Ergänzen einer fehlenden Quelle genau eine validierte MP4-Datei an. Die
Video-ID wird vor dem Speichern der Datei vergeben. Das Thumbnail entsteht in P06.
