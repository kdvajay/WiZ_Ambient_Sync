"""Loopback-only command bridge for PhoneBox shortcuts."""

from __future__ import annotations

import hmac
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from PySide6.QtCore import QObject, Signal


PHONEBOX_BRIDGE_HOST = "127.0.0.1"
PHONEBOX_BRIDGE_PORT = 8767


class PhoneBoxBridge(QObject):
    """Accept authenticated sync, light and scene commands from this computer only."""

    action_requested = Signal(str)

    def __init__(self, token: str):
        super().__init__()
        self.token = token
        owner = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, _format, *_args):
                return

            def _reply(self, code: int, payload: dict):
                raw = json.dumps(payload).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(raw)

            def do_POST(self):
                if self.client_address[0] != PHONEBOX_BRIDGE_HOST:
                    self._reply(403, {"error": "loopback only"})
                    return
                expected = "Bearer " + owner.token
                supplied = self.headers.get("Authorization", "")
                if not hmac.compare_digest(supplied, expected):
                    self._reply(401, {"error": "unauthorized"})
                    return
                action = urlsplit(self.path).path.removeprefix("/api/").strip("/")
                if action in {"start", "stop", "toggle"}:
                    owner.action_requested.emit(action)
                    self._reply(202, {"accepted": action})
                    return
                if action.startswith("action/"):
                    try:
                        action_id = int(action.split("/", 1)[1])
                    except (TypeError, ValueError):
                        self._reply(400, {"error": "action must be an integer"})
                        return
                    if not 1 <= action_id <= 11:
                        self._reply(400, {"error": "action is outside the allowed range"})
                        return
                    owner.action_requested.emit(f"widget:{action_id}")
                    self._reply(202, {"accepted": action_id})
                    return
                else:
                    self._reply(404, {"error": "unknown action"})
                    return

        self.server = ThreadingHTTPServer((PHONEBOX_BRIDGE_HOST, PHONEBOX_BRIDGE_PORT), Handler)
        self.server.daemon_threads = True
        self.thread = threading.Thread(target=self.server.serve_forever, name="PhoneBox bridge", daemon=True)

    def start(self):
        self.thread.start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()
