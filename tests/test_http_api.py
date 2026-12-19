#!/usr/bin/env python3
"""Smoke-test the HTTP server API, locking behavior, and static assets."""

from __future__ import annotations

import json
import re
import sys
import tempfile
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import server
from game.engine import GameEngine


def req(base: str, path: str, method: str = "GET", body: dict | None = None) -> tuple[int, dict | str]:
    data = None if body is None else json.dumps(body).encode("utf-8")
    r = urllib.request.Request(
        base + path,
        data=data,
        method=method,
        headers={"Content-Type": "application/json"} if data is not None else {},
    )
    try:
        with urllib.request.urlopen(r, timeout=5) as resp:
            raw = resp.read().decode("utf-8")
            try:
                return resp.status, json.loads(raw)
            except json.JSONDecodeError:
                return resp.status, raw
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8")
        return exc.code, json.loads(raw)


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        server.ENGINE = GameEngine(Path(tmp), server.LEVELS)
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.WargameHandler)
        port = httpd.server_address[1]
        t = threading.Thread(target=httpd.serve_forever, daemon=True)
        t.start()
        base = f"http://127.0.0.1:{port}"

        try:
            code, html = req(base, "/")
            assert code == 200 and "BLP://WARGAME" in html

            code, levels = req(base, "/api/levels")
            assert code == 200 and levels["total"] == 100 and levels["unlocked_max"] == 1

            # Level 2 must be locked (403)
            code, err = req(base, "/api/level/2")
            assert code == 403, f"Expected 403 for locked Level 2, got {code}: {err}"

            # Level 1 unlocked -> read flag via terminal exec -> submit -> unlocks Level 2
            code, d1 = req(base, "/api/level/1")
            assert code == 200 and d1["id"] == 1

            code, ex = req(base, "/api/level/1/exec", method="POST", body={"command": "cat readme.txt"})
            assert code == 200
            flag = re.search(r"BLP1\{[^}]+\}", ex["stdout"]).group(0)

            code, sub = req(base, "/api/level/1/submit_flag", method="POST", body={"flag": flag})
            assert code == 200 and sub["correct"] is True and sub["unlocked_max"] == 2

            code, d2 = req(base, "/api/level/2")
            assert code == 200 and d2["id"] == 2
            print("HTTP API + Level Lock/Unlock + Web UI smoke test PASSED!")
        finally:
            httpd.shutdown()
            httpd.server_close()


if __name__ == "__main__":
    main()
