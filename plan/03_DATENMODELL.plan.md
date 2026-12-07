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
| created_at | Erstellungsdatum |
| updated_at | Änderungsdatum |

Relation Category 1:n Video; eine Kategorie pro Video. Vorschlag: `PROTECT` verhindert das versehentliche Löschen belegter Kategorien. HLS-Pfade werden aus Video-ID und erlaubter Auflösung gebildet, nicht aus ungeprüften Request-Pfaden. Keine Segment-Modelle erforderlich. Die erforderliche Job-/Generationskennung und ein möglicher Fehlerstatus-Text werden bei der Umsetzung festgelegt, falls nötig zur sicheren Wiederholung und Bereinigung.

## Zustände

```mermaid
stateDiagram-v2
  [*] --> pending
  pending --> processing
  processing --> ready
  processing --> failed
  failed --> pending: erneute Verarbeitung
```

Nur Ready-Videos dürfen in der Liste erscheinen und über Streaming-Endpunkte ausgeliefert werden. Bei Fehlern bleiben keine teilweise veröffentlichten HLS-Dateien erreichbar. Standardreihenfolge `-created_at`; für gleiche Zeitstempel wird `-id` als stabiler Tie-Breaker vorgeschlagen.
