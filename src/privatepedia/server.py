from __future__ import annotations

import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .config import AppConfig
from .engine import run_query
from .indexer import build_index, load_index


def make_handler(config: AppConfig):
    web_root = Path(__file__).parent / "web"

    class Handler(BaseHTTPRequestHandler):
        def _send_json(self, payload: dict, status: int = 200) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _send_file(self, name: str, content_type: str) -> None:
            path = web_root / name
            body = path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path == "/":
                self._send_file("index.html", "text/html; charset=utf-8")
                return
            if parsed.path == "/app.css":
                self._send_file("app.css", "text/css; charset=utf-8")
                return
            if parsed.path == "/app.js":
                self._send_file("app.js", "application/javascript; charset=utf-8")
                return
            if parsed.path == "/api/status":
                note_count = 0
                if config.index_path.exists():
                    note_count = load_index(config.index_path)["note_count"]
                self._send_json(
                    {
                        "vault_path": str(config.vault_path),
                        "index_path": str(config.index_path),
                        "index_exists": config.index_path.exists(),
                        "note_count": note_count,
                        "llm_enabled": config.llm.enabled,
                    }
                )
                return
            if parsed.path == "/api/query":
                query = parse_qs(parsed.query).get("q", [""])[0]
                if not query.strip():
                    self._send_json({"error": "Missing query"}, status=400)
                    return
                self._send_json(run_query(query, config))
                return
            self.send_error(HTTPStatus.NOT_FOUND)

        def do_POST(self) -> None:
            if self.path != "/api/reindex":
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            index = build_index(config.vault_path, config.index_path)
            self._send_json(
                {
                    "status": "ok",
                    "note_count": index["note_count"],
                    "index_path": str(config.index_path),
                }
            )

    return Handler


def serve(config: AppConfig, host: str, port: int) -> None:
    server = ThreadingHTTPServer((host, port), make_handler(config))
    print(f"Serving Privatepedia on http://{host}:{port}")
    server.serve_forever()
