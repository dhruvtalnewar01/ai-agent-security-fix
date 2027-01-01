"""The Approval Desk web page. Run from the repository folder with:

    python -m desk.server

Then open http://127.0.0.1:8000 in your browser. It uses only Python's own
web server, so nothing needs installing. Every click runs the real assistant.
"""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from desk.core import Desk

PAGE = Path(__file__).with_name("page.html")
desk = Desk()


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body, content_type):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _json(self, payload):
        self._send(200, json.dumps(payload), "application/json")

    def do_GET(self):
        if self.path == "/":
            self._send(200, PAGE.read_text(encoding="utf-8"), "text/html; charset=utf-8")
        elif self.path == "/api/jobs":
            self._json([desk.view(job) for job in reversed(list(desk.jobs.values()))])
        else:
            self._send(404, "Not found", "text/plain")

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            self._send(400, "Bad JSON", "text/plain")
            return
        if self.path == "/api/submit":
            job = desk.submit(str(body.get("message", "")), body.get("customer_id") or None)
            self._json(desk.view(job))
        elif self.path == "/api/decide":
            job = desk.jobs.get(body.get("job_id"))
            if job is None:
                self._send(404, "No such job", "text/plain")
                return
            desk.decide(job.id, str(body.get("key", "")), bool(body.get("approve")))
            self._json(desk.view(job))
        else:
            self._send(404, "Not found", "text/plain")

    def log_message(self, *args):
        pass  # keep the terminal quiet


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8000), Handler)
    print("Approval Desk is running at http://127.0.0.1:8000  (press Ctrl+C to stop)")
    server.serve_forever()
