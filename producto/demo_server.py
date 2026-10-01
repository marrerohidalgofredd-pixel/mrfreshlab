from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from integration_v010_to_v011 import MrfreshV011

ROOT = Path(__file__).resolve().parent
HOST = "127.0.0.1"
PORT = 8765
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)
APP = MrfreshV011(DATA_DIR / "demo_memory.db")


def load_demo_reports() -> dict:
    return json.loads((ROOT / "demo_reports.json").read_text(encoding="utf-8"))


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, content_type: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path in {"/", "/oficina_v011.html"}:
            return self._send(200, "text/html; charset=utf-8", (ROOT / "oficina_v011.html").read_bytes())
        if path == "/api/state":
            state = APP.build_state(load_demo_reports())
            return self._send(200, "application/json; charset=utf-8", json.dumps(state, ensure_ascii=False, indent=2).encode("utf-8"))
        if path == "/api/memory":
            return self._send(200, "application/json; charset=utf-8", json.dumps(APP.memory.snapshot(), ensure_ascii=False, indent=2).encode("utf-8"))
        if path == "/health":
            return self._send(200, "text/plain; charset=utf-8", b"ok")
        return self._send(404, "text/plain; charset=utf-8", b"not found")

    def log_message(self, fmt: str, *args) -> None:
        print("[v0.11]", fmt % args)


if __name__ == "__main__":
    print(f"Mrfresh Trading Floor v0.11 -> http://{HOST}:{PORT}")
    print("Modo: PAPER_ONLY | Red de Memoria persistente activa | Demo con datos sintéticos.")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
