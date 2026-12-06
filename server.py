#!/usr/bin/env python3
"""Start the local SQL trainer using python3 server.py."""

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from engine import BY_ID, exercise_data, grade, reveal
from lessons import EXAM, EXERCISES, LECTURES

WEB = Path(__file__).resolve().parent / "web"
ASSETS = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/styles.css": ("styles.css", "text/css; charset=utf-8"),
}
CATALOG = {
    "lectures": [{"id": number, "title": title, "description": desc}
                 for number, title, desc in LECTURES],
    "exercises": [task.public() for task in EXERCISES],
    "exam": [{"id": task, "points": points} for task, points in EXAM],
}


class TrainerHandler(BaseHTTPRequestHandler):
    def respond(self, status, data, content_type="application/json; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def json(self, data, status=200):
        self.respond(status, json.dumps(data, ensure_ascii=False, allow_nan=False).encode("utf-8"))

    def do_GET(self):
        path = urlsplit(self.path).path
        if path in ASSETS:
            filename, content_type = ASSETS[path]
            self.respond(200, (WEB / filename).read_bytes(), content_type)
            return
        if path == "/api/catalog":
            self.json(CATALOG)
            return

        endpoint, _, task_id = path.rpartition("/")
        exercise = BY_ID.get(task_id)
        if endpoint == "/api/data" and exercise:
            self.json({"tables": exercise_data(exercise)})
        elif endpoint == "/api/solution" and exercise:
            self.json({"sql": exercise.solution, "hint": exercise.hint})
        elif endpoint == "/api/hint" and exercise:
            self.json({"hint": exercise.hint})
        elif endpoint == "/api/expected" and exercise:
            self.json(reveal(exercise))
        else:
            self.json({"message": "Diese Seite existiert nicht."}, 404)

    def do_POST(self):
        if self.headers.get_content_type() != "application/json":
            self.json({"message": "Diese Anfrage erwartet JSON."}, 415)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 100_000:
                raise ValueError
            body = json.loads(self.rfile.read(size))
            if not isinstance(body, dict):
                raise ValueError
        except (ValueError, UnicodeError):
            self.json({"message": "Die Anfrage enthält ungültige Daten."}, 400)
            return

        path = urlsplit(self.path).path
        endpoint, _, task_id = path.rpartition("/")
        if endpoint == "/api/grade" and task_id in BY_ID:
            self.json(grade(BY_ID[task_id], body.get("sql", "")))
        elif path == "/api/exam" and isinstance(body.get("answers"), dict):
            answers = body["answers"]
            results = []
            for exam_id, points in EXAM:
                feedback = grade(BY_ID[exam_id], answers.get(exam_id, ""))
                results.append({"id": exam_id, "status": feedback["status"], "message": feedback["message"],
                                "points": points if feedback["status"] == "correct" else 0})
            self.json({"score": sum(item["points"] for item in results), "results": results})
        else:
            self.json({"message": "Unbekannte Aufgabe oder ungültige Anfrage."}, 404)


def main():
    parser = argparse.ArgumentParser(description="Lokaler SQL Klausurtrainer")
    parser.add_argument("--port", type=int, default=8765, help="Lokaler Port (Standard: 8765)")
    args = parser.parse_args()
    try:
        with ThreadingHTTPServer(("127.0.0.1", args.port), TrainerHandler) as server:
            print(f"SQL Klausurtrainer läuft auf http://127.0.0.1:{server.server_port}", flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        print("\nSQL Klausurtrainer beendet.")
    except OSError as error:
        parser.exit(1, f"Der lokale Server konnte nicht gestartet werden: {error}\n")


if __name__ == "__main__":
    main()
