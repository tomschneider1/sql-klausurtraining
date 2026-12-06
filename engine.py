import math
import re
import sqlite3
import time
from collections import Counter
from contextlib import contextmanager
from pathlib import Path

from lessons import EXERCISES, INITIAL_SQL

ROOT = Path(__file__).parent
DATA = (ROOT / "data.sql").read_text(encoding="utf-8")
VARIANTS = (ROOT / "variants.sql").read_text(encoding="utf-8")
BY_ID = {exercise.id: exercise for exercise in EXERCISES}

SQL_PARTS = re.compile(
    r"--[^\r\n]*|/\*[\s\S]*?\*/|'(?:''|[^'])*'|\"(?:\"\"|[^\"])*\"|`(?:``|[^`])*`|\[[^\]]*\]|[A-Za-z_][A-Za-z_0-9]*"
)
COMMENT = re.compile(r"--[^\r\n]*|/\*[\s\S]*?\*/")
REQUIRED_SYNTAX = {
    "06-08": (("SELECT", 2),),
    "06-09": (("SELECT", 2),),
    "08-01": (("JOIN", 2),),
    "08-06": (("LEFT JOIN", 1), ("UNION", 1)),
    "09-04": (("WITH", 1),),
}


# SQLite accepts LIMIT and the window syntax used in the course. These functions
# use MySQL's behavior, including the distinction between bytes and characters.
def mysql_substring(value, start, length=None):
    if value is None or start is None:
        return None
    start = int(start)
    if start == 0:
        return ""
    index = max(len(value) + start, 0) if start < 0 else start - 1
    return value[index:] if length is None else value[index:index + max(int(length), 0)]


@contextmanager
def database(exercise, variant=False):
    conn = sqlite3.connect(":memory:", isolation_level=None)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(DATA)
        if variant:
            conn.executescript(VARIANTS)
        if exercise.id in INITIAL_SQL:
            conn.executescript(INITIAL_SQL[exercise.id])
        conn.create_function("CHAR_LENGTH", 1, lambda value: None if value is None else len(str(value)))
        conn.create_function("CHARACTER_LENGTH", 1, lambda value: None if value is None else len(str(value)))
        conn.create_function("LENGTH", 1, lambda value: None if value is None else len(value if isinstance(value, bytes) else str(value).encode("utf-8")))
        conn.create_function("CONCAT", -1, lambda *values: None if None in values else "".join(map(str, values)))
        conn.create_function("SUBSTRING", 2, mysql_substring)
        conn.create_function("SUBSTRING", 3, mysql_substring)
        if hasattr(conn, "setlimit"):
            conn.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 160_000)
        yield conn
    finally:
        conn.close()


def active_tokens(sql):
    return [match[0].upper() for match in SQL_PARTS.finditer(sql) if match[0][0].isalpha() or match[0][0] == "_"]


def split_statements(sql):
    statements = []
    end = 0
    for delimiter in re.finditer(";", sql):
        position = delimiter.end()
        if sqlite3.complete_statement(sql[end:position]):
            statements.append(sql[end:position])
            end = position
    if COMMENT.sub("", sql[end:]).strip():
        statements.append(sql[end:])
    return [part for part in statements if COMMENT.sub("", part).strip(" ;\r\n\t")]


def quote(identifier):
    return '"' + identifier.replace('"', '""') + '"'


def track_execution(conn):
    writes = []
    reads = set()
    transactions = []
    restricted_functions = {"load_extension", "readfile", "writefile"}
    restricted = {
        sqlite3.SQLITE_ATTACH, sqlite3.SQLITE_DETACH, sqlite3.SQLITE_PRAGMA,
        sqlite3.SQLITE_CREATE_VTABLE, sqlite3.SQLITE_DROP_VTABLE,
    }

    def authorize(action, first, second, _database, _trigger):
        if action in restricted or (action == sqlite3.SQLITE_FUNCTION and second in restricted_functions):
            return sqlite3.SQLITE_DENY
        if action in {sqlite3.SQLITE_INSERT, sqlite3.SQLITE_UPDATE, sqlite3.SQLITE_DELETE}:
            writes.append((first, conn.in_transaction))
        if action == sqlite3.SQLITE_READ:
            reads.add(first.lower())
        if action == sqlite3.SQLITE_TRANSACTION:
            transactions.append(first)
        return sqlite3.SQLITE_OK

    return authorize, writes, reads, transactions


def execute(conn, exercise, sql):
    statements = split_statements(sql)
    if not statements:
        raise ValueError("Gib zuerst ein SQL-Statement ein.")
    if len(statements) > 20:
        raise ValueError("Es sind höchstens 20 Statements pro Versuch möglich.")
    if exercise.kind == "query":
        if len(statements) != 1:
            raise ValueError("Für diese Aufgabe genügt eine einzelne Abfrage.")
        conn.execute("PRAGMA query_only = ON")

    authorize, writes, reads, transactions = track_execution(conn)
    conn.set_authorizer(authorize)
    deadline = time.monotonic() + 0.6
    conn.set_progress_handler(lambda: int(time.monotonic() > deadline), 1000)
    try:
        for statement in statements:
            # START TRANSACTION is the form shown in VL08.
            if active_tokens(statement) == ["START", "TRANSACTION"]:
                statement = "BEGIN TRANSACTION"
            cursor = conn.execute(statement)
            if exercise.kind == "query":
                if not cursor.description:
                    raise ValueError("Die Abfrage muss eine Ergebnistabelle liefern.")
                if exercise.id == "09-06" and "german_books" not in reads:
                    raise ValueError("Verwende für diese Abfrage die bereitgestellte View german_books.")
                rows = cursor.fetchmany(501)
                if len(rows) > 500:
                    raise ValueError("Die Abfrage liefert mehr als 500 Zeilen.")
                return [item[0] for item in cursor.description], rows
            if cursor.description:
                cursor.close()
        if conn.in_transaction:
            raise ValueError("Die Transaktion ist noch offen. Schließe sie mit COMMIT oder ROLLBACK ab.")
        if exercise.kind == "transaction":
            if transactions != ["BEGIN", "COMMIT"] or not writes or not all(inside for _, inside in writes):
                raise ValueError("Führe beide Änderungen innerhalb einer gemeinsamen Transaktion aus und bestätige sie mit COMMIT.")
    finally:
        conn.set_authorizer(None)
        conn.set_progress_handler(None, 0)
    return None


def normalize_type(value):
    value = re.sub(r"\s+", "", value.upper())
    return "INT" if value == "INTEGER" else value


def normalize_default(value):
    if value is None or value.upper() == "NULL":
        return None
    return value


def schema_and_data(conn):
    schema, contents = {}, {}
    objects = conn.execute(
        "SELECT type, name, tbl_name FROM sqlite_schema WHERE substr(name, 1, 7) != 'sqlite_' ORDER BY name"
    ).fetchall()
    for kind, name, table in objects:
        name_sql = quote(name)
        if kind in {"table", "view"}:
            fields = [
                (column.lower(), normalize_type(data_type), bool(not_null or pk),
                 normalize_default(default), pk, hidden)
                for _, column, data_type, not_null, default, pk, hidden
                in conn.execute(f"PRAGMA table_xinfo({name_sql})")
            ]
            foreign_keys = sorted(
                rows for rows in conn.execute(f"PRAGMA foreign_key_list({name_sql})")
            )
            # Group FK columns by declaration and ignore the engine-assigned IDs.
            foreign = {}
            for key, sequence, target, source_column, target_column, *rules in foreign_keys:
                foreign.setdefault(key, []).append((sequence, target.lower(), source_column.lower(),
                    target_column.lower() if target_column else None, *rules))
            indexes = sorted(
                (origin, index_signature(conn, index, unique, partial))
                for _, index, unique, origin, partial in conn.execute(f"PRAGMA index_list({name_sql})")
                if origin == "u"
            )
            schema[(kind, name.lower())] = (fields, sorted(foreign.values(), key=repr), indexes)
            contents[(kind, name.lower())] = Counter(conn.execute(f"SELECT * FROM {name_sql}"))
        elif kind == "index":
            for _, index, unique, _, partial in conn.execute(f"PRAGMA index_list({quote(table)})"):
                if index == name:
                    schema[(kind, name.lower())] = (table.lower(), index_signature(conn, index, unique, partial))
        else:
            schema[(kind, name.lower())] = (table.lower(),)
    return schema, contents


def index_signature(conn, index, unique, partial):
    columns = tuple(
        (name.lower() if name else None, descending, collation)
        for _, _, name, descending, collation, is_key
        in conn.execute(f"PRAGMA index_xinfo({quote(index)})") if is_key
    )
    return unique, partial, columns


def preview(conn, table):
    name_sql = quote(table)
    kind = conn.execute(
        "SELECT type FROM sqlite_schema WHERE name = ? COLLATE NOCASE", (table,)
    ).fetchone()
    if not kind or kind[0] not in {"table", "view"}:
        return {"name": table, "missing": True}
    columns = [
        {"name": column, "type": data_type, "pk": pk, "required": bool(not_null or pk), "default": default}
        for _, column, data_type, not_null, default, pk in conn.execute(f"PRAGMA table_info({name_sql})")
    ]
    for _, _, target, column, ref, *_ in conn.execute(f"PRAGMA foreign_key_list({name_sql})"):
        for field in columns:
            if field["name"] == column:
                field["references"] = f"{target}.{ref or 'Primärschlüssel'}"
    indexes = [
        {"name": index, "unique": bool(unique), "columns": [
            item[2] for item in conn.execute(f"PRAGMA index_info({quote(index)})")
        ]}
        for _, index, unique, origin, _ in conn.execute(f"PRAGMA index_list({name_sql})")
        if origin != "pk"
    ]
    rows = json_rows(conn.execute(f"SELECT * FROM {name_sql} LIMIT 60").fetchall())
    return {"name": table, "kind": kind[0], "columns": columns, "rows": rows, "indexes": indexes,
            "count": conn.execute(f"SELECT COUNT(*) FROM {name_sql}").fetchone()[0]}


def json_rows(rows):
    return [[
        value.hex() if isinstance(value, bytes)
        else str(value) if isinstance(value, float) and not math.isfinite(value)
        else value
        for value in row
    ] for row in rows]


def compare_rows(actual, expected, ordered):
    if len(actual[0]) != len(expected[0]):
        return f"Erwartet werden {len(expected[0])} Spalten. Deine Abfrage liefert {len(actual[0])}."
    # Integer and floating-point representations of the same value compare
    # equally. Text and NULL retain their own types, as do repeated rows.
    def normalized(rows):
        return [tuple(round(cell, 8) if isinstance(cell, float) else cell for cell in row) for row in rows]

    found, target = normalized(actual[1]), normalized(expected[1])
    if Counter(found) != Counter(target):
        if len(found) != len(target):
            return f"Erwartet werden {len(target)} Zeilen. Deine Abfrage liefert {len(found)}."
        return "Mindestens ein Wert oder die Reihenfolge der ausgewählten Spalten weicht ab."
    if ordered and found != target:
        return "Die Zeilen stimmen, aber ihre Sortierung weicht ab."
    return None


def validate_syntax(exercise, sql):
    words = " " + " ".join(active_tokens(sql)) + " "
    for syntax, minimum in REQUIRED_SYNTAX.get(exercise.id, ()):
        if len(re.findall(r"(?<= )" + syntax + r"(?= )", words)) < minimum:
            name = "eine Unterabfrage" if syntax == "SELECT" else syntax
            return f"Zum geforderten Lösungsweg gehört {name}."
    return None


def exercise_data(exercise):
    with database(exercise) as conn:
        return [preview(conn, table) for table in exercise.tables]


def reveal(exercise):
    with database(exercise) as conn:
        result = execute(conn, exercise, exercise.solution)
        if exercise.kind == "query":
            return {"columns": result[0], "rows": json_rows(result[1])}
        return {"tables": [preview(conn, table) for table in exercise.tables]}


def grade(exercise, sql):
    if not isinstance(sql, str) or not sql.strip():
        return {"status": "empty", "message": "Gib zuerst ein SQL-Statement ein."}
    if len(sql) > 12_000:
        return {"status": "error", "message": "Das SQL-Statement ist zu lang."}

    display = {}
    for variant in (False, True):
        with database(exercise, variant) as actual, database(exercise, variant) as expected:
            reference = execute(expected, exercise, exercise.solution)
            try:
                result = execute(actual, exercise, sql)
                if exercise.kind == "query":
                    issue = compare_rows(result, reference, exercise.ordered)
                    if not variant:
                        display = {"columns": result[0], "rows": json_rows(result[1])}
                else:
                    deadline = time.monotonic() + 0.6
                    actual.set_progress_handler(lambda: int(time.monotonic() > deadline), 1000)
                    actual_schema, actual_data = schema_and_data(actual)
                    expected_schema, expected_data = schema_and_data(expected)
                    issue = None
                    if actual_schema != expected_schema:
                        issue = "Die Tabellen, Spalten, Schlüssel, Indizes oder Views weichen vom geforderten Schema ab."
                    elif actual_data != expected_data:
                        issue = "Der Datenbestand nach der Ausführung entspricht noch nicht der Aufgabe."
                    if not variant:
                        display = {"tables": [preview(actual, table) for table in exercise.tables]}
            except (sqlite3.Error, ValueError, OverflowError) as error:
                message = str(error)
                if "interrupted" in message:
                    message = "Die Abfrage hat zu lange gedauert. Prüfe deine Verknüpfungen und Bedingungen."
                elif "unrecognized token" in message or "syntax error" in message:
                    message = f"Syntaxfehler: {message}"
                elif "FOREIGN KEY constraint failed" in message:
                    message = "Ein Fremdschlüssel verhindert die Änderung. Prüfe die Reihenfolge oder die referenzierte ID."
                elif "no such table" in message or "no such column" in message:
                    message = f"Tabelle oder Spalte nicht gefunden: {message}"
                if variant:
                    return {"status": "incorrect", "message": f"Mit variierten Übungsdaten schlägt das Statement fehl. {message}", **display}
                return {"status": "error", "message": message}

            if issue:
                if variant:
                    issue = "Mit variierten Übungsdaten weicht das Ergebnis ab. Prüfe, ob deine Abfrage unabhängig von den sichtbaren Beispieldaten funktioniert."
                return {"status": "incorrect", "message": issue, **display}

    issue = validate_syntax(exercise, sql)
    if issue:
        return {"status": "incorrect", "message": issue, **display}
    return {"status": "correct", "message": "Richtig gelöst. Dein SQL liefert das geforderte Ergebnis.", **display}
