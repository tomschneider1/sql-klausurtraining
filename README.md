# SQL Klausurtrainer

Lokale Übungsseite für Datenbanken I + II. Die 43 Aufgaben sind nach VL04 bis VL09 geordnet und verwenden eine durchgängige Buchhandlungs-Datenbank. Jede Aufgabe ist neu formuliert und verweist auf die passenden PDF-Seiten.

## Starten

Im Projektordner im Terminal ausführen.

```sh
python3 server.py
```

[SQL Klausurtrainer öffnen](http://127.0.0.1:8765). Zum Beenden im Terminal `Ctrl+C` drücken. Falls Port 8765 belegt ist, kannst du mit `python3 server.py --port 8766` starten und die entsprechende Adresse öffnen. Benötigt Python 3.9 oder neuer mit SQLite 3.26 oder neuer. Der Trainer benötigt weder einen MySQL-Server noch zusätzliche Pakete oder eine Internetverbindung.

## Üben

| Vorlesung | Übungen |
| --- | --- |
| VL04 | Tabellen, Primär- und Fremdschlüssel, `INSERT` |
| VL05 | `SELECT`, `WHERE`, `LIKE`, `ORDER BY`, `UPDATE`, `DELETE`, `ALTER TABLE` |
| VL06 | `DISTINCT`, Aggregatfunktionen, `GROUP BY`, `HAVING`, Unterabfragen |
| VL07 | `INNER JOIN`, `LEFT JOIN`, fehlende Werte, Index |
| VL08 | m:n- und Self Joins, `UNION`, `LIMIT`, Transaktionen |
| VL09 | Aggregation mit JOIN, Window-Funktionen, CTEs, Views |

- Wähle eine Vorlesung und eine Aufgabe. Schema und Beispieldaten stehen neben dem Editor.
- Schreibe dein SQL und prüfe es mit **Ausführen & prüfen** oder **⌘/Strg + Enter**. Hinweise, Soll-Ergebnis und Musterlösung lassen sich einzeln anzeigen.
- Für Abfragen zählt das tatsächlich berechnete Ergebnis. Sortierung wird geprüft, wenn die Aufgabe sie verlangt. Bei Änderungen zählt der resultierende Datenbankzustand. Jeder Versuch beginnt mit frischen Übungsdaten und wird zusätzlich mit variierten Daten geprüft.
- Das **20-Punkte-Training** besteht aus sechs ausgewählten Basisaufgaben. Bearbeite sie in beliebiger Reihenfolge und werte sie gemeinsam aus. Die Übungspunkte werden pro Aufgabe vollständig vergeben.
- SQL-Entwürfe und Lernfortschritt werden im Browser für die verwendete Adresse gespeichert.

## SQL-Dialekt

Die Folien verwenden MySQL. Lokal führt SQLite die Abfragen aus. Die Musterlösungen orientieren sich an der gemeinsamen Syntax. Der Trainer unterstützt zusätzlich unter anderem `START TRANSACTION`, `CHAR_LENGTH`, `LENGTH` in Bytes und `CONCAT`. Die Aufgaben verweisen auf eine geeignete Variante, wenn sich der Dialekt an der Stelle unterscheidet. MySQL-spezifische Verwaltungsbefehle wie `CREATE DATABASE`, `SHOW TABLES` und `GRANT` liegen außerhalb des Übungsumfangs.
