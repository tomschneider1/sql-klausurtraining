from dataclasses import dataclass
from textwrap import dedent


@dataclass(frozen=True)
class Exercise:
    id: str
    title: str
    prompt: str
    solution: str
    hint: str
    sheets: str
    tables: tuple[str, ...]
    kind: str = "query"
    ordered: bool = False
    extra: bool = False

    def public(self):
        return {
            "id": self.id, "title": self.title, "prompt": self.prompt,
            "sheets": self.sheets, "tables": self.tables,
            "kind": self.kind, "extra": self.extra,
        }


def exercise(id, title, prompt, solution, hint, sheets, tables, **options):
    return Exercise(id, title, prompt, dedent(solution).strip(), hint, sheets,
                    tuple(tables.split()), **options)


LECTURES = [
    ("04", "Schema & Einfügen", "Tabellen, Schlüssel und erste Datensätze"),
    ("05", "Filtern & Ändern", "SELECT, WHERE, LIKE, UPDATE, DELETE und ALTER TABLE"),
    ("06", "Gruppieren & Unterabfragen", "DISTINCT, Aggregatfunktionen, HAVING und Subqueries"),
    ("07", "Tabellen verbinden", "INNER JOIN, LEFT JOIN, NULL und Indizes"),
    ("08", "Vertiefung & Transaktionen", "m:n, Self Join, UNION, LIMIT und Transaktionen"),
    ("09", "Erweiterte SQL-Syntax", "Window-Funktionen, CTEs und Views"),
]

EXERCISES = [
    exercise("04-01", "Genre-Tabelle anlegen",
             "Der Buchladen braucht eine Tabelle genres. Lege die Spalten id (INT, Primärschlüssel) und name (VARCHAR(80), Pflichtfeld) in dieser Reihenfolge an.",
             """
             CREATE TABLE genres (
                 id INT PRIMARY KEY,
                 name VARCHAR(80) NOT NULL
             );
             """,
             "PRIMARY KEY kennzeichnet den Primärschlüssel. Für ein Pflichtfeld ergänzt du NOT NULL.",
             "30–34", "genres", kind="schema"),
    exercise("04-02", "Aufbewahrungsorte anlegen",
             "Lege die Tabelle shelves mit diesen Spalten in der angegebenen Reihenfolge an: id (INT, Primärschlüssel), code (VARCHAR(20), Pflichtfeld, eindeutig) und floor (INT, Pflichtfeld, Vorgabewert 0).",
             """
             CREATE TABLE shelves (
                 id INT PRIMARY KEY,
                 code VARCHAR(20) NOT NULL UNIQUE,
                 floor INT NOT NULL DEFAULT 0
             );
             """,
             "UNIQUE sichert die Eindeutigkeit. DEFAULT gibt an, welcher Wert beim Einfügen ohne diese Spalte verwendet wird.",
             "30–34", "shelves", kind="schema"),
    exercise("04-03", "Buchausleihe modellieren",
             "Lege die Tabelle loans mit id (INT, Primärschlüssel), book_id (INT, Pflichtfeld, Fremdschlüssel auf books.id) und loan_date (DATE, Pflichtfeld) in dieser Reihenfolge an.",
             """
             CREATE TABLE loans (
                 id INT PRIMARY KEY,
                 book_id INT NOT NULL,
                 loan_date DATE NOT NULL,
                 FOREIGN KEY (book_id) REFERENCES books(id)
             );
             """,
             "Du kannst den Fremdschlüssel als eigene Tabellenbedingung unter den Spalten definieren.",
             "27, 30–34", "books loans", kind="schema"),
    exercise("04-04", "Neue Sprache eintragen",
             "Trage Portugiesisch mit der ID 20 in die Tabelle languages ein.",
             """
             INSERT INTO languages (id, name)
             VALUES (20, 'Portugiesisch');
             """,
             "Nenne nach INSERT INTO die Tabelle und die Spalten. Die Werte kommen in derselben Reihenfolge nach VALUES.",
             "38–41", "languages", kind="change"),
    exercise("04-05", "Zwei Verlage aufnehmen",
             "Erfasse in publishers zwei neue Verlage. Zeilenmeer hat die ID 20 und sitzt in Bremen. Lesefeld hat die ID 21 und sitzt in Mainz.",
             """
             INSERT INTO publishers (id, name, city)
             VALUES (20, 'Zeilenmeer', 'Bremen'),
                    (21, 'Lesefeld', 'Mainz');
             """,
             "Nach VALUES kannst du mehrere in Klammern gesetzte Datensätze mit Komma aneinanderreihen.",
             "38–41", "publishers", kind="change"),
    exercise("05-01", "Buchtitel und Preise",
             "Für eine Preisliste werden die Titel und Preise aller Bücher benötigt. Gib title und price in dieser Reihenfolge aus.",
             "SELECT title, price FROM books;",
             "Setze die gewünschten Spalten nach SELECT und die Quelltabelle nach FROM.",
             "12, 14", "books"),
    exercise("05-02", "Veröffentlichungen seit 2023",
             "Welche Bücher wurden ab 2023 veröffentlicht? Gib Titel und Erscheinungsjahr aus. Sortiere nach Jahr aufsteigend und bei gleichem Jahr alphabetisch nach Titel.",
             """
             SELECT title, publ_year
             FROM books
             WHERE publ_year >= 2023
             ORDER BY publ_year, title;
             """,
             "Das Jahr 2023 gehört zur Ergebnismenge. ORDER BY kann mehrere Spalten in Prioritätsreihenfolge enthalten.",
             "14–20", "books", ordered=True),
    exercise("05-03", "Bücher für ein Budget",
             "Welche Bücher aus den Jahren 2024 oder 2025 kosten höchstens 30 Euro? Gib Titel und Preis aus.",
             """
             SELECT title, price
             FROM books
             WHERE publ_year IN (2024, 2025) AND price <= 30;
             """,
             "Die Jahresbedingung lässt sich mit IN oder mit einer geklammerten OR-Bedingung formulieren. Nutze AND für die Preisobergrenze.",
             "15–19", "books"),
    exercise("05-04", "Titel mit P",
             "Der Buchladen sucht alle Titel, die mit P beginnen. Gib nur die Titel aus.",
             "SELECT title FROM books WHERE title LIKE 'P%';",
             "Bei LIKE steht % für beliebig viele Zeichen. Entscheide, an welcher Stelle der Platzhalter stehen muss.",
             "17–19", "books"),
    exercise("05-05", "SQL oder Linux im Titel",
             "Finde alle Titel, die irgendwo SQL oder Linux enthalten. Gib nur die Titel aus.",
             """
             SELECT title
             FROM books
             WHERE title LIKE '%SQL%' OR title LIKE '%Linux%';
             """,
             "Schreibe für jeden Suchbegriff einen eigenen LIKE-Ausdruck und verknüpfe beide mit OR.",
             "15–19", "books"),
    exercise("05-06", "Fehlende Erscheinungsjahre",
             "Bei welchen Büchern fehlt das Erscheinungsjahr? Gib ID und Titel aus.",
             "SELECT id, title FROM books WHERE publ_year IS NULL;",
             "Fehlende Werte prüfst du mit IS NULL.",
             "14–16", "books"),
    exercise("05-07", "Buchpreis korrigieren",
             "Das Buch mit der ID 7 kostet ab sofort 26,90 Euro. Ändere ausschließlich seinen Preis.",
             "UPDATE books SET price = 26.90 WHERE id = 7;",
             "SET beschreibt die Änderung. WHERE beschränkt sie auf die entsprechende ID. Dezimalstellen trennst du in SQL mit einem Punkt.",
             "22–24", "books", kind="change"),
    exercise("05-08", "Alten Archivband entfernen",
             "Der Archivband mit der ID 13 hat einen Eintrag in written_by. Entferne zuerst sämtliche Autorenzuordnungen dieses Buchs und anschließend das Buch selbst. Andere Einträge bleiben erhalten.",
             """
             DELETE FROM written_by WHERE book_id = 13;
             DELETE FROM books WHERE id = 13;
             """,
             "Lösche zuerst die Zeile auf der Seite mit dem Fremdschlüssel. Für beide DELETE-Befehle brauchst du eine WHERE-Bedingung.",
             "22–24", "books written_by", kind="change"),
    exercise("05-09", "Verlagswebsite ergänzen",
             "Erweitere publishers um die Spalte website vom Typ VARCHAR(256). Der Wert darf fehlen.",
             "ALTER TABLE publishers ADD COLUMN website VARCHAR(256);",
             "ALTER TABLE verändert eine vorhandene Tabelle. ADD COLUMN ergänzt eine Spalte.",
             "27–28", "publishers", kind="schema"),
    exercise("05-10", "Übergeordnete Kategorie ergänzen",
             "Die Tabelle collections hat bisher id und name. Ergänze die optionale Spalte parent_id vom Typ INT, die auf collections.id verweist.",
             """
             ALTER TABLE collections
             ADD COLUMN parent_id INT REFERENCES collections(id);
             """,
             "Die Kindkategorie speichert die ID ihrer Elternkategorie. Der Fremdschlüssel verweist auf dieselbe Tabelle.",
             "31–34", "collections", kind="schema", extra=True),
    exercise("06-01", "Verlagsstädte auflisten",
             "In welchen Städten gibt es mindestens einen Verlag? Gib die Städte ohne Wiederholungen in alphabetischer Reihenfolge aus.",
             "SELECT DISTINCT city FROM publishers ORDER BY city;",
             "DISTINCT entfernt doppelte Zeilen aus der Ergebnismenge.",
             "11–12, 21", "publishers", ordered=True),
    exercise("06-02", "Deutschsprachige Bücher zählen",
             "Wie viele Bücher sind auf Deutsch erschienen? Verwende language_id 1 und gib nur die Anzahl aus.",
             "SELECT COUNT(*) FROM books WHERE language_id = 1;",
             "WHERE wählt zuerst die passenden Bücher aus. COUNT(*) zählt anschließend diese Zeilen.",
             "15–21", "books"),
    exercise("06-03", "Verlage je Stadt zählen",
             "Wie viele Verlage gibt es pro Stadt? Gib Stadt und Anzahl aus, alphabetisch nach Stadt sortiert.",
             """
             SELECT city, COUNT(*) AS anzahl
             FROM publishers
             GROUP BY city
             ORDER BY city;
             """,
             "Die Stadt ist die Gruppierungsspalte. COUNT(*) berechnet für jede Gruppe die Anzahl.",
             "15–21", "publishers", ordered=True),
    exercise("06-04", "Städte mit mehreren Verlagen",
             "Gib Stadt und Anzahl der Verlage für alle Städte aus, in denen mindestens zwei Verlage sitzen.",
             """
             SELECT city, COUNT(*) AS anzahl
             FROM publishers
             GROUP BY city
             HAVING COUNT(*) >= 2;
             """,
             "Die Bedingung betrifft gruppierte Ergebnisse. Nutze HAVING nach GROUP BY.",
             "17–21", "publishers"),
    exercise("06-05", "Durchschnittspreis je Sprache",
             "Gib je bekannter Sprach-ID den Durchschnittspreis der Bücher aus. Runde auf zwei Nachkommastellen und liefere Sprach-ID und Durchschnitt.",
             """
             SELECT language_id, ROUND(AVG(price), 2) AS durchschnitt
             FROM books
             WHERE language_id IS NOT NULL
             GROUP BY language_id;
             """,
             "Entferne fehlende Sprach-IDs vor der Gruppierung. Runde das Ergebnis von AVG, nicht die Einzelpreise.",
             "15–20, 23–24", "books"),
    exercise("06-06", "Länge der Buchtitel",
             "Gib Titel und Anzahl seiner Zeichen aus. Auch Umlaute zählen jeweils als ein Zeichen.",
             "SELECT title, CHAR_LENGTH(title) AS zeichen FROM books;",
             "CHAR_LENGTH zählt Zeichen. In MySQL zählt LENGTH dagegen Bytes.",
             "25–27", "books"),
    exercise("06-07", "Teurer als der Durchschnitt",
             "Welche Bücher kosten mehr als der Durchschnittspreis aller Bücher? Gib Titel und Preis aus.",
             """
             SELECT title, price
             FROM books
             WHERE price > (SELECT AVG(price) FROM books);
             """,
             "Die Unterabfrage liefert genau einen Vergleichswert: den Durchschnitt über alle Bücher.",
             "29–33", "books"),
    exercise("06-08", "Bücher aus Hamburg",
             "Welche Bücher stammen von Verlagen aus Hamburg? Gib die Titel aus. Formuliere die Abfrage mit einer Unterabfrage.",
             """
             SELECT title
             FROM books
             WHERE publisher_id IN (
                 SELECT id FROM publishers WHERE city = 'Hamburg'
             );
             """,
             "In der Unterabfrage werden die IDs der Hamburger Verlage ermittelt. IN prüft, ob die jeweilige publisher_id zu diesen IDs gehört.",
             "29–33", "books publishers"),
    exercise("06-09", "Verlage ohne Titel aus 2024",
             "Welche Verlage haben 2024 kein Buch veröffentlicht? Gib ihre Namen aus. Nutze eine Unterabfrage.",
             """
             SELECT name
             FROM publishers
             WHERE id NOT IN (
                 SELECT publisher_id
                 FROM books
                 WHERE publ_year = 2024 AND publisher_id IS NOT NULL
             );
             """,
             "Sammle zuerst die Verlags-IDs aller Bücher aus 2024. Schließe diese IDs mit NOT IN aus und filtere fehlende Verlags-IDs in der Unterabfrage heraus.",
             "29–33", "publishers books", extra=True),
    exercise("07-01", "Buchtitel mit Sprache",
             "Gib für Bücher mit bekannter Sprache den Titel und den Sprachnamen aus.",
             """
             SELECT b.title, l.name
             FROM books b
             INNER JOIN languages l ON b.language_id = l.id;
             """,
             "Die Sprach-ID aus books entspricht der ID in languages. Verknüpfe diese beiden Spalten in ON.",
             "8–16", "books languages"),
    exercise("07-02", "Bücher aus zwei Städten",
             "Welche Bücher wurden von Verlagen in Hamburg oder Stuttgart veröffentlicht? Gib Titel und Verlagsname aus.",
             """
             SELECT b.title, p.name
             FROM books b
             INNER JOIN publishers p ON b.publisher_id = p.id
             WHERE p.city IN ('Hamburg', 'Stuttgart');
             """,
             "Verbinde die Tabellen über die Verlags-ID und filtere die Stadt aus publishers.",
             "11–16", "books publishers"),
    exercise("07-03", "Sprache für alle Bücher",
             "Gib Titel und Sprachnamen für alle Bücher aus. Bei einem Buch ohne zugeordnete Sprache soll der Sprachname NULL sein.",
             """
             SELECT b.title, l.name
             FROM books b
             LEFT JOIN languages l ON b.language_id = l.id;
             """,
             "Bei LEFT JOIN bleiben alle Zeilen der linken Tabelle erhalten. Setze books links.",
             "18–21", "books languages"),
    exercise("07-04", "Ungenutzte Sprachen",
             "Welche Sprachen sind keinem einzigen Buch zugeordnet? Gib nur den Namen der Sprache aus.",
             """
             SELECT l.name
             FROM languages l
             LEFT JOIN books b ON b.language_id = l.id
             WHERE b.id IS NULL;
             """,
             "Starte mit languages und suche die JOIN-Zeilen, in denen auf der Buchseite kein Primärschlüssel vorhanden ist.",
             "18–21", "languages books"),
    exercise("07-05", "Bücher je Sprache, auch ohne Treffer",
             "Gib je Sprache ihren Namen und die Anzahl zugeordneter Bücher aus. Sprachen ohne Bücher sollen mit der Anzahl 0 erscheinen.",
             """
             SELECT l.name, COUNT(b.id) AS anzahl
             FROM languages l
             LEFT JOIN books b ON b.language_id = l.id
             GROUP BY l.id, l.name;
             """,
             "COUNT(b.id) zählt nur vorhandene Buch-IDs. COUNT(*) würde auch die Zeile einer Sprache ohne Treffer zählen.",
             "18–21", "languages books"),
    exercise("07-06", "Index für Erscheinungsjahre",
             "Lege einen gewöhnlichen, nicht eindeutigen Index namens idx_books_year auf der Spalte publ_year der Tabelle books an.",
             "CREATE INDEX idx_books_year ON books (publ_year);",
             "Nutze CREATE INDEX und gib nach ON die Tabelle und die zu indizierende Spalte an.",
             "26–31", "books", kind="schema", extra=True),
    exercise("08-01", "Bücher einer Autorin",
             "Welche Bücher hat Mira Vogel geschrieben? Gib die Titel aus und verbinde die drei beteiligten Tabellen mit JOIN.",
             """
             SELECT b.title
             FROM books b
             JOIN written_by w ON b.id = w.book_id
             JOIN authors a ON a.id = w.author_id
             WHERE a.name = 'Mira Vogel';
             """,
             "written_by ist die Zwischentabelle. Verbinde sie einmal mit books und einmal mit authors.",
             "11–14", "books written_by authors"),
    exercise("08-02", "Unterkategorien mit Oberkategorie",
             "Gib den Namen jeder Unterkategorie und daneben den Namen ihrer direkten Oberkategorie aus. Kategorien ohne Oberkategorie entfallen.",
             """
             SELECT child.name, parent.name
             FROM categories child
             JOIN categories parent ON child.parent_id = parent.id;
             """,
             "categories wird zweimal verwendet. Verschiedene Aliase geben den beiden Tabellenzugriffen unterschiedliche Rollen.",
             "11–13", "categories"),
    exercise("08-03", "Namen für die Suche zusammenführen",
             "Erstelle eine gemeinsame, einspaltige alphabetische Liste aller Autoren- und Verlagsnamen. Jede Zeichenkette soll höchstens einmal erscheinen.",
             """
             SELECT name FROM authors
             UNION
             SELECT name FROM publishers
             ORDER BY name;
             """,
             "Beide SELECT-Abfragen liefern genau eine Spalte. UNION entfernt doppelte Ergebniszeilen.",
             "8–10", "authors publishers", ordered=True, extra=True),
    exercise("08-04", "Die drei teuersten Bücher",
             "Gib Titel und Preis der drei teuersten Bücher aus. Sortiere den Preis absteigend und bei gleichem Preis den Titel alphabetisch.",
             "SELECT title, price FROM books ORDER BY price DESC, title LIMIT 3;",
             "Sortiere zuerst, begrenze dann die Anzahl der Ergebniszeilen mit LIMIT.",
             "15–17", "books", ordered=True),
    exercise("08-05", "Veröffentlichungsstärkste Jahre",
             "Gib die drei Jahre mit den meisten erschienenen Büchern und jeweils die Anzahl aus. Unbekannte Jahre entfallen. Sortiere nach Anzahl absteigend und bei Gleichstand nach Jahr absteigend.",
             """
             SELECT publ_year, COUNT(*) AS anzahl
             FROM books
             WHERE publ_year IS NOT NULL
             GROUP BY publ_year
             ORDER BY anzahl DESC, publ_year DESC
             LIMIT 3;
             """,
             "Filtere zuerst unbekannte Jahre. Zähle pro Jahr und sortiere nach COUNT(*) oder dessen Alias.",
             "15–17", "books", ordered=True, extra=True),
    exercise("08-06", "Bücher und Verlage vollständig",
             "Gib Buchtitel und Verlagsnamen aus. Berücksichtige auch Bücher ohne Verlag und Verlage ohne Bücher. Nutze dafür LEFT JOIN und UNION als MySQL-kompatiblen Ersatz für einen FULL OUTER JOIN.",
             """
             SELECT b.title, p.name
             FROM books b
             LEFT JOIN publishers p ON b.publisher_id = p.id
             UNION ALL
             SELECT b.title, p.name
             FROM publishers p
             LEFT JOIN books b ON b.publisher_id = p.id
             WHERE b.id IS NULL;
             """,
             "Der erste LEFT JOIN holt alle Bücher. Der zweite Zweig liefert die bislang fehlenden Verlage. Behalte in beiden Zweigen dieselbe Spaltenreihenfolge bei.",
             "8–10", "books publishers", extra=True),
    exercise("08-07", "Betrag atomar umbuchen",
             "Buche 35 Euro von Konto 1 auf Konto 2 um. Führe beide Änderungen gemeinsam in einer Transaktion aus und bestätige sie.",
             """
             START TRANSACTION;
             UPDATE accounts SET balance = balance - 35 WHERE id = 1;
             UPDATE accounts SET balance = balance + 35 WHERE id = 2;
             COMMIT;
             """,
             "Starte vor den beiden UPDATE-Befehlen eine Transaktion. COMMIT bestätigt die Änderungen zusammen.",
             "19–22", "accounts", kind="transaction", extra=True),
    exercise("09-01", "Durchschnittliche Titellänge je Sprache",
             "Gib für jede Sprache, der mindestens ein Buch zugeordnet ist, den Sprachnamen und die durchschnittliche Titellänge aus. Runde auf zwei Nachkommastellen.",
             """
             SELECT l.name, ROUND(AVG(CHAR_LENGTH(b.title)), 2) AS laenge
             FROM languages l
             JOIN books b ON b.language_id = l.id
             GROUP BY l.id, l.name;
             """,
             "Verbinde die Tabellen und berechne den Durchschnitt von CHAR_LENGTH je Sprache.",
             "8–9", "languages books"),
    exercise("09-02", "Bücher je Sprache nummerieren",
             "Gib Sprachnamen, Titel und eine laufende Nummer je Sprache aus. Berücksichtige nur Bücher mit bekannter Sprache. Innerhalb jeder Sprache wird nach Titel und bei gleichem Titel nach Buch-ID aufsteigend nummeriert.",
             """
             SELECT l.name, b.title,
                    ROW_NUMBER() OVER (PARTITION BY l.id ORDER BY b.title, b.id) AS nummer
             FROM languages l
             JOIN books b ON b.language_id = l.id;
             """,
             "ROW_NUMBER startet je PARTITION BY neu. Das ORDER BY in OVER steuert die Nummerierung.",
             "10–15", "languages books", extra=True),
    exercise("09-03", "Vorheriges Buch anzeigen",
             "Liste alle Bücher mit Sprach-ID 1 auf. Gib ID, Titel und den Titel des jeweils vorherigen Buchs in aufsteigender Buch-ID aus. Beim ersten Buch steht im dritten Feld NULL. Sortiere auch die Ausgabe nach ID.",
             """
             SELECT id, title, LAG(title) OVER (ORDER BY id) AS vorheriger_titel
             FROM books
             WHERE language_id = 1
             ORDER BY id;
             """,
             "LAG greift auf die vorherige Zeile der im Fenster definierten Reihenfolge zu.",
             "16", "books", ordered=True, extra=True),
    exercise("09-04", "Verlagsstatistik mit CTE",
             "Gib die Namen und Buchanzahlen aller Verlage mit mindestens drei Büchern aus. Ermittle die Buchanzahl pro Verlag in einer CTE und verwende sie in der Hauptabfrage.",
             """
             WITH books_per_publisher AS (
                 SELECT publisher_id, COUNT(*) AS anzahl
                 FROM books
                 WHERE publisher_id IS NOT NULL
                 GROUP BY publisher_id
             )
             SELECT p.name, b.anzahl
             FROM publishers p
             JOIN books_per_publisher b ON p.id = b.publisher_id
             WHERE b.anzahl >= 3;
             """,
             "WITH speichert ein Zwischenergebnis für das Statement. Verbinde es in der Hauptabfrage über die Verlags-ID mit publishers.",
             "18–24", "books publishers", extra=True),
    exercise("09-05", "Sicht für deutschsprachige Bücher",
             "Lege eine View namens german_books an, die ID und Titel aller Bücher mit Sprach-ID 1 enthält. Die View-Spalten sollen id und title heißen.",
             """
             CREATE VIEW german_books AS
             SELECT id, title FROM books WHERE language_id = 1;
             """,
             "Auf CREATE VIEW und den Namen folgt AS und anschließend die SELECT-Abfrage.",
             "25–29", "books german_books", kind="schema", extra=True),
    exercise("09-06", "Sicht nach SQL-Titeln durchsuchen",
             "Die View german_books mit id und title existiert bereits. Wähle aus dieser View die Titel aus, in denen irgendwo SQL vorkommt.",
             "SELECT title FROM german_books WHERE title LIKE '%SQL%';",
             "Eine View kannst du in FROM wie eine Tabelle abfragen.",
             "25–29", "german_books", extra=True),
]

EXAM = [("04-01", 3), ("05-03", 3), ("05-07", 3), ("06-04", 4), ("07-03", 4), ("08-04", 3)]

INITIAL_SQL = {
    "05-10": """
        CREATE TABLE collections (id INT PRIMARY KEY, name VARCHAR(80) NOT NULL);
        INSERT INTO collections VALUES (1, 'Zeitschriften'), (2, 'Fachzeitschriften');
    """,
    "09-06": """
        CREATE VIEW german_books AS SELECT id, title FROM books WHERE language_id = 1;
    """,
}
