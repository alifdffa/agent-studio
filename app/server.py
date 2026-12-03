"""Agent Studio web server — Python stdlib only, no dependencies.

Serves the static UI and a small JSON API:
  GET  /api/jobs            list jobs
  POST /api/jobs            {"scenario": "..."} -> creates + runs a job
  GET  /api/jobs/<id>       one job
  POST /api/jobs/<id>/approve   {"approve": true|false} (QA must have passed)
  GET  /demo/video          the gravity test Short, if present
  GET  /                    the UI

Run:  python3 app/server.py   (or: python3 -m app.server from repo root)
"""
import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "pipeline"))

import runner  # noqa: E402
from stages import WHATIF_DIR  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(ROOT, "static")
PORT = int(os.environ.get("PORT", "8000"))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):  # keep the console quiet
        pass

    def _json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path, ctype):
        with open(path, "rb") as f:
            data = f.read()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/api/jobs":
            self._json(runner.list_jobs())
        elif u.path.startswith("/api/jobs/"):
            job_id = u.path.split("/")[3]
            try:
                self._json(runner.load_job(job_id))
            except FileNotFoundError:
                self._json({"error": "job not found"}, 404)
        elif u.path == "/demo/video":
            video = os.path.join(WHATIF_DIR, "edits",
                                 "whatif-test-01-gravitasi.mp4")
            if os.path.isfile(video):
                self._send_file(video, "video/mp4")
            else:
                self._json({"error": "demo video not present"}, 404)
        elif u.path in ("/", "/index.html"):
            self._send_file(os.path.join(STATIC, "index.html"), "text/html")
        elif u.path == "/app.js":
            self._send_file(os.path.join(STATIC, "app.js"),
                            "application/javascript")
        elif u.path == "/style.css":
            self._send_file(os.path.join(STATIC, "style.css"), "text/css")
        else:
            self._json({"error": "not found"}, 404)

    def do_POST(self):
        u = urlparse(self.path)
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length) or b"{}")
        if u.path == "/api/jobs":
            scenario = (body.get("scenario") or "").strip()
            if not scenario:
                self._json({"error": "scenario is required"}, 400)
                return
            job = runner.new_job(scenario)
            threading.Thread(target=runner.run_job, args=(job["id"],),
                             daemon=True).start()
            self._json(job, 202)
        elif u.path.startswith("/api/jobs/") and u.path.endswith("/approve"):
            job_id = u.path.split("/")[3]
            try:
                job = runner.approve_job(job_id, bool(body.get("approve", True)))
                self._json(job)
            except Exception as e:  # noqa: BLE001
                self._json({"error": str(e)}, 400)
        else:
            self._json({"error": "not found"}, 404)


if __name__ == "__main__":
    print(f"Agent Studio on http://localhost:{PORT}  (Ctrl-C to stop)")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
