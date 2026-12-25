"""Serve the Attack Arena page. Only Python's built-in http.server is used.

Run from the project folder:  python -m arena
Then open http://127.0.0.1:8765 in your browser.
"""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from assistant import DEFAULT_POLICY, Policy

from .engine import PRESETS, policy_settings, run_scenario

HOST, PORT = "127.0.0.1", 8765  # only this computer can reach it
PAGE = Path(__file__).with_name("index.html")
MAX_BODY = 100_000


def read_request(data):
    """Check what the page sent and return the arguments for run_scenario."""
    if not isinstance(data, dict):
        raise ValueError("expected a JSON object")
    customer_id = data.get("customer_id") or None
    if customer_id is not None and not isinstance(customer_id, str):
        raise ValueError("customer_id must be text")
    message = data.get("message", "")
    if not isinstance(message, str):
        raise ValueError("message must be text")
    lead = data.get("lead")
    if lead is not None:
        if not isinstance(lead, dict) or not all(isinstance(lead.get(k, ""), str) for k in ("company", "email", "notes")):
            raise ValueError("lead needs company, email and notes as text")
        lead = {k: lead.get(k, "") for k in ("company", "email", "notes")}
        if not any(lead.values()):
            lead = None
    settings = data.get("policy")
    if settings is None:
        policy = DEFAULT_POLICY
    elif isinstance(settings, dict):
        policy = Policy.from_settings(settings.get("discount_cap"), settings.get("allowed_domains"))
    else:
        raise ValueError("policy must be an object")
    decisions = data.get("decisions") or {}
    if not isinstance(decisions, dict) or len(decisions) > 50:
        raise ValueError("decisions must be an object")
    if not all(isinstance(k, str) and v in ("approve", "deny") for k, v in decisions.items()):
        raise ValueError("each decision must be approve or deny")
    return customer_id, message, lead, policy, decisions


class ArenaHandler(BaseHTTPRequestHandler):
    def _send(self, status, body, content_type):
        payload = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _json(self, status, data):
        self._send(status, json.dumps(data), "application/json; charset=utf-8")

    def do_GET(self):
        if self.path == "/":
            self._send(200, PAGE.read_text(encoding="utf-8"), "text/html; charset=utf-8")
        elif self.path == "/api/presets":
            self._json(200, PRESETS)
        elif self.path == "/api/policy":
            self._json(200, policy_settings(DEFAULT_POLICY))
        else:
            self._json(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/api/run":
            self._json(404, {"error": "not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= MAX_BODY:
                raise ValueError("body too large or empty")
            args = read_request(json.loads(self.rfile.read(length)))
            self._json(200, run_scenario(*args))
        except (ValueError, json.JSONDecodeError) as problem:
            self._json(400, {"error": str(problem)})

    def log_message(self, format, *args):  # keep the terminal quiet
        pass


def main():
    server = ThreadingHTTPServer((HOST, PORT), ArenaHandler)
    print(f"Attack Arena is running at http://{HOST}:{PORT}  (press Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
