#!/usr/bin/env python3
"""Mare Nostrum 1600 - local game server with a shared save folder.

Serves the game folder on 127.0.0.1 and keeps the game's storage (career save,
settings, hall of fame) in one JSON file, so every browser sees the same save.

API (JSON, only from 127.0.0.1):
  GET  /api/ping            -> {"mn1600": true, "version": 1, "dataDir": "..."}
  GET  /api/storage         -> {"savedAt": <ms or 0>, "keys": {"mn1600_save": "...", ...}}
  POST /api/storage         body {"savedAt": <ms>, "keys": {...}} -> {"ok": true}
                            (full snapshot; only keys starting with "mn1600_")
  POST /api/backup          body {"reason": "...", "keys": {...}} -> {"ok": true, "file": "..."}
  POST /api/quit            -> {"ok": true}; the server stops ~1 s later

Files:  <data>/storage.json, <data>/storage.json.bak, <data>/backups/*.json
Usage:  mn1600-server.py --dir ~/Projects/mare-nostrum-1600 [--port 8000] [--data ~/.marenostrum]
"""
import argparse
import http.server
import json
import os
import socketserver
import sys
import threading
import time

MAX_BODY = 32 * 1024 * 1024
LOCK = threading.Lock()


def atomic_write(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def clean_keys(obj):
    keys = obj.get("keys") if isinstance(obj, dict) else None
    if not isinstance(keys, dict):
        raise ValueError("keys missing")
    out = {}
    for k, v in keys.items():
        if isinstance(k, str) and k.startswith("mn1600_") and isinstance(v, str):
            out[k] = v
    return out


def make_handler(game_dir, data_dir, server_ref):
    storage = os.path.join(data_dir, "storage.json")
    backups = os.path.join(data_dir, "backups")

    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=game_dir, **kw)

        def log_message(self, fmt, *args):
            pass

        def end_headers(self):
            # always fresh game files while developing
            self.send_header("Cache-Control", "no-store")
            super().end_headers()

        def _json(self, code, obj):
            body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _body(self):
            n = int(self.headers.get("Content-Length") or 0)
            if n <= 0 or n > MAX_BODY:
                raise ValueError("bad length")
            return json.loads(self.rfile.read(n).decode("utf-8"))

        def _local(self):
            return self.client_address[0] in ("127.0.0.1", "::1")

        def do_GET(self):
            path = self.path.split("?", 1)[0]
            if path == "/api/ping":
                return self._json(200, {"mn1600": True, "version": 1, "dataDir": data_dir})
            if path == "/api/storage":
                with LOCK:
                    try:
                        with open(storage, encoding="utf-8") as f:
                            data = json.load(f)
                    except FileNotFoundError:
                        data = {"savedAt": 0, "keys": {}}
                    except Exception:
                        data = {"savedAt": 0, "keys": {}, "error": "storage.json unreadable"}
                return self._json(200, data)
            return super().do_GET()

        def do_POST(self):
            path = self.path.split("?", 1)[0]
            if not self._local():
                return self._json(403, {"ok": False})
            try:
                if path == "/api/storage":
                    obj = self._body()
                    keys = clean_keys(obj)
                    saved_at = int(obj.get("savedAt") or time.time() * 1000)
                    text = json.dumps({"savedAt": saved_at, "keys": keys}, ensure_ascii=False)
                    with LOCK:
                        if os.path.exists(storage):
                            try:
                                os.replace(storage, storage + ".bak")
                            except OSError:
                                pass
                        atomic_write(storage, text)
                    return self._json(200, {"ok": True, "savedAt": saved_at})
                if path == "/api/backup":
                    obj = self._body()
                    keys = clean_keys(obj)
                    reason = "".join(c for c in str(obj.get("reason") or "backup") if c.isalnum() or c in "-_")[:40]
                    os.makedirs(backups, exist_ok=True)
                    name = time.strftime("%Y%m%d-%H%M%S") + "-" + (reason or "backup") + ".json"
                    with LOCK:
                        atomic_write(os.path.join(backups, name),
                                     json.dumps({"savedAt": int(time.time() * 1000), "keys": keys}, ensure_ascii=False))
                    return self._json(200, {"ok": True, "file": name})
                if path == "/api/quit":
                    self._json(200, {"ok": True})
                    threading.Timer(1.0, lambda: server_ref[0].shutdown()).start()
                    return
            except Exception as e:  # bad request
                return self._json(400, {"ok": False, "error": str(e)})
            return self._json(404, {"ok": False})

    return Handler


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--data", default=os.path.expanduser("~/.marenostrum"))
    a = ap.parse_args()
    game_dir = os.path.abspath(os.path.expanduser(a.dir))
    data_dir = os.path.abspath(os.path.expanduser(a.data))
    os.makedirs(data_dir, exist_ok=True)
    ref = [None]
    srv = Server(("127.0.0.1", a.port), make_handler(game_dir, data_dir, ref))
    ref[0] = srv
    print(f"Mare Nostrum 1600 server: http://localhost:{a.port}/index.html  (saves: {data_dir})", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    srv.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
