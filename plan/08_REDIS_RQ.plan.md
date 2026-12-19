# Redis und Django RQ

[Planungsübersicht](00_START.plan.md)

## Cache

Django Redis nutzt Datenbank 1, den Präfix `videoflix` und 900 Sekunden TTL
für die gemeinsamen Ready-Videometadaten. Die API authentifiziert zuerst
den Aufruf. Sie ergänzt Host und Schema der Thumbnail-URL nach dem Cache-Lesen.

Nach dem Speichern oder Löschen von Videos und Kategorien wechselt die
Cache-Generation erst nach dem Datenbank-Commit. Das gilt auch beim Wechsel
auf Ready im Worker. Eine zeitgleich begonnene Abfrage kann die vorige Liste
nur unter dem vorigen Schlüssel ablegen. Abfragen innerhalb einer laufenden
Transaktion lesen direkt aus PostgreSQL.

Bei Redis-Fehlern liest die API weiterhin aus PostgreSQL und protokolliert den
Ausfall. Wenn der Generationswechsel wegen eines Redis-Ausfalls scheitert,
kann nach Wiederkehr ein alter Eintrag bis zum Ablauf seiner TTL sichtbar sein.

## Queue

Redis DB 0, `default`-Queue, Default-Timeout 900 Sekunden. Worker wird durch unverändertes Entrypoint-Skript gestartet. Überwachung im Django-RQ-Admin nur für berechtigte Mitarbeiter.

| Job | Zweck |
| --- | --- |
| Aktivierungsmail | Versand nach erfolgreicher Registrierung |
| Reset-Mail | Versand nach gültiger Reset-Anfrage |
| Videokonvertierung | HLS in drei Auflösungen und Thumbnail |
| Cleanup | Zugehörige Dateien nach Löschung entfernen |

Alle Jobs erst nach DB-Commit enqueuen. Ein fehlgeschlagenes Enqueue ist gesondert vom fehlgeschlagenen Job zu behandeln; kein dauerhaft unbemerkter Pending-Account oder Videozustand. Die konkrete Wiederherstellungsstrategie (Admin-Requeue bzw. erneuter zulässiger Versand) wird im jeweiligen Paket festgelegt. Kein weiterer Queue-Dienst ohne Bedarf.

## Wiederholungen und Zustände

Bis zu drei Wiederholungsversuche nach dem ersten Versuch bei temporären Fehlern. Permanente Validierungsfehler nicht wiederholen. Da `rqworker default` ohne `--with-scheduler` gestartet wird, sind verzögerte RQ-Retries nicht ohne Weiteres verfügbar. Vorgesehen sind unmittelbar mögliche Retries; die gewählte RQ-Version und die Unterscheidung temporärer/permanenter Fehler im echten Worker prüfen. Beim letzten Fehler Status Failed setzen, nicht bereits bei einem Zwischenversuch. Worker-Abbruch und Timeout dürfen den Status nicht unbemerkt auf Processing lassen. Idempotente Verarbeitung und Cleanup, sichere Wiederholung im Admin.

Der 900-Sekunden-Timeout gilt pro Job. Ob drei Konvertierungen in einem Job zuverlässig möglich sind, wird mit echter FFmpeg-Laufzeit getestet. Bei Bedarf Auflösungen in kleinere Jobs aufteilen; das ist noch keine beschlossene Änderung der Architektur. Große Uploads, Queue-Wartezeit für E-Mails und fehlende separate Worker-Supervision sind Grenzen des Kurs-Setups.

Referenzen: [Django RQ](https://github.com/rq/django-rq), [RQ Retries](https://python-rq.org/docs/exceptions/), [django-redis](https://github.com/jazzband/django-redis).

## Nachweis in P02b

Der vorhandene django-rq-Modus on_db_commit verschiebt das Enqueue bis zum Commit.
Rollback und sichtbare Redis-Fehler sind getestet. Temporäre SMTP-Fehler liefern
RQ 3.0.1 ein Retry(max=3) zurück; das nutzt dessen begrenzte unmittelbare
Wiederholung. Ein permanenter Versandfehler wird als allgemeiner RuntimeError
ausgelöst und nicht wiederholt. Tests mit Redis und forkenden RQ-Workern prüfen
den abschließenden Failed-Status und maximal drei Retries. Videojobs und deren
Abbruchverhalten folgen später.

## Registrierung und Wiederaufnahme

P02c legt das inaktive Konto in einer Transaktion an. Erst nach Commit wird der
Job eingereiht. Bei einem Redis-Fehler gibt der Endpunkt 503 zurück und
protokolliert die Konto-ID. Das Konto bleibt erhalten. Der Admin kann nach
Wiederherstellung von Redis einen Aktivierungsjob für dieses Konto einreihen.
Die Schritte stehen in der [E-Mail-Dokumentation](../docs/EMAIL_SERVICE.md#activation-recovery).

## Reset-Mail

Der Reset-Job verwendet dieselbe Queue und dieselben Wiederholungsregeln wie die
Aktivierungsmail. Ein Redis-Fehler beim Einreihen wird ohne E-Mail-Adresse und
Token protokolliert. Die API antwortet weiterhin generisch. Sobald Redis wieder
erreichbar ist, kann der Benutzer einen neuen Reset-Link anfordern.

## Videojobs in P06b

Der Admin reserviert eine UUID für Pending-Videos mit Quelle. Das Einreihen
in die vorhandene `default`-Queue erfolgt nach dem PostgreSQL-Commit. Schlägt
das Einreihen fehl, erscheint das Video als Failed und der Fehler wird im
Backend protokolliert. Der Worker beansprucht einen Auftrag per atomarem
Statuswechsel. Überholte Aufträge können keine fertigen Dateien veröffentlichen.

Vorübergehende Betriebssystemfehler erlauben bis zu drei unmittelbare
Wiederholungen. Bei anderen Fehlern oder ausgeschöpften Versuchen setzt
der Job Failed und entfernt unvollständige Ausgaben. RQ meldet gestoppte
und verwaiste Jobs über Rückrufe. Die Worker-Klasse behandelt außerdem
einen abrupt beendeten Konvertierungsprozess. Ein verwaister Auftrag wird
bei der nächsten RQ-Registry-Bereinigung erkannt. P06c ergänzt die manuelle
Wiederholung im Admin.

## Wiederholung und Bereinigung in P06c

Die Admin-Aktion **Retry selected video conversions** nimmt fehlgeschlagene
Videos mit vorhandener Quelldatei und Pending-Videos ohne aktiven RQ-Auftrag an.
Sie bereinigt Teilergebnisse und vergibt für die Wiederholung eine neue UUID.
Aktiv eingereihte und laufende Aufträge werden übersprungen.

Einzelnes Löschen im Admin nutzt dieselbe Zeilensperre wie die Verarbeitung.
Nach Commit entfernt ein Auftrag in der `default`-Queue die Quelldatei,
HLS-Varianten und Vorschaudateien. Der Auftrag ist wiederholbar und überspringt
vorhandene Datensätze. Bei Redis-Ausfall beim Einreihen läuft die Bereinigung
direkt nach Commit. Der Status Processing sperrt das Löschen.
