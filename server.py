#!/usr/bin/env python3
"""BLP Chapter 1 Wargame — Lightweight Python Web Server."""

from __future__ import annotations

import argparse
import json
import mimetypes
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

from game.ch01 import load_ch01_levels
from game.engine import GameEngine

ROOT_DIR = Path(__file__).resolve().parent
WEB_DIR = ROOT_DIR / "web"

LEVELS = load_ch01_levels()
ENGINE: GameEngine | None = None


def get_engine() -> GameEngine:
    """Return the singleton GameEngine, initializing it lazily."""
    global ENGINE
    if ENGINE is None:
        ENGINE = GameEngine(ROOT_DIR, LEVELS)
    return ENGINE


class WargameHandler(BaseHTTPRequestHandler):
    """Serves static frontend assets and JSON API routes for the wargame."""

    server_version = "BLP-Wargame/1.0"

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        # Keep console output clean and concise
        return

    def _send_json(self, payload: dict, status: int = HTTPStatus.OK) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def _serve_static(self, rel_path: str) -> None:
        clean = "index.html" if rel_path in ("", "/") else rel_path.lstrip("/")
        target = (WEB_DIR / clean).resolve()
        if not target.is_relative_to(WEB_DIR.resolve()) or not target.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "Not Found")
            return
        ctype, _ = mimetypes.guess_type(str(target))
        data = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", f"{ctype or 'application/octet-stream'}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/levels":
            self._send_json(get_engine().list_levels())
            return

        if path.startswith("/api/level/"):
            parts = path.strip("/").split("/")
            if len(parts) == 3 and parts[2].isdigit():
                lvl_id = int(parts[2])
                try:
                    self._send_json(get_engine().get_level_detail(lvl_id))
                except PermissionError as exc:
                    self._send_json({"error": str(exc)}, status=HTTPStatus.FORBIDDEN)
                except KeyError as exc:
                    self._send_json({"error": str(exc)}, status=HTTPStatus.NOT_FOUND)
                return

            if len(parts) == 4 and parts[2].isdigit() and parts[3] == "file":
                lvl_id = int(parts[2])
                query = dict(
                    kv.split("=", 1) for kv in parsed.query.split("&") if "=" in kv
                )
                rel = unquote(query.get("path", ""))
                try:
                    self._send_json(get_engine().read_file(lvl_id, rel))
                except PermissionError as exc:
                    self._send_json({"error": str(exc)}, status=HTTPStatus.FORBIDDEN)
                except (FileNotFoundError, ValueError) as exc:
                    self._send_json({"error": str(exc)}, status=HTTPStatus.NOT_FOUND)
                return

        self._serve_static(path)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/reset_progress":
            self._send_json(get_engine().reset_progress())
            return

        parts = path.strip("/").split("/")
        if len(parts) == 4 and parts[0] == "api" and parts[1] == "level" and parts[2].isdigit():
            lvl_id = int(parts[2])
            action = parts[3]
            try:
                body = self._read_json_body()
                if action == "exec":
                    self._send_json(get_engine().exec_command(lvl_id, str(body.get("command", ""))))
                elif action == "write_file":
                    self._send_json(
                        get_engine().write_file(lvl_id, str(body.get("path", "")), str(body.get("content", "")))
                    )
                elif action == "verify":
                    self._send_json(get_engine().verify_level(lvl_id))
                elif action == "submit_flag":
                    self._send_json(get_engine().submit_flag(lvl_id, str(body.get("flag", ""))))
                elif action == "reset":
                    get_engine().ensure_sandbox(lvl_id, reset=True)
                    self._send_json(get_engine().get_level_detail(lvl_id))
                else:
                    self._send_json({"error": "Unknown action"}, status=HTTPStatus.NOT_FOUND)
            except PermissionError as exc:
                self._send_json({"error": str(exc)}, status=HTTPStatus.FORBIDDEN)
            except (KeyError, ValueError) as exc:
                self._send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
            return

        self._send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Beginning Linux Programming Chapter 1 Web Game")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8080, help="Bind port (default: 8080)")
    args = parser.parse_args()

    get_engine()
    httpd = ThreadingHTTPServer((args.host, args.port), WargameHandler)
    print(f"BLP Chapter 1 Wargame running at http://{args.host}:{args.port}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
        httpd.server_close()


if __name__ == "__main__":
    main()
