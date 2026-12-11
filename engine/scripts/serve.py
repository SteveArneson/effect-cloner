#!/usr/bin/env python3
"""Serve a folder on localhost with HTTP Range support, so videos in the pick, compare and gallery pages can seek
frame by frame. Python's plain http.server can't seek video.

    serve.py [--dir FOLDER] [--port 8765] [--open PATH]

If the port is busy it tries the next 20. --open PATH opens http://127.0.0.1:<port>/PATH in your browser.
--detach runs the server on its own (it keeps going after this command returns) and stops it after 2 idle hours.
"""
from __future__ import annotations

import argparse
import os
import re
from functools import partial
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer


class RangeHandler(SimpleHTTPRequestHandler):
    def send_head(self):
        rng = self.headers.get("Range")
        path = self.translate_path(self.path)
        if not rng or os.path.isdir(path) or not os.path.exists(path):
            return super().send_head()
        m = re.match(r"bytes=(\d*)-(\d*)", rng)
        size = os.path.getsize(path)
        if not m:
            return super().send_head()
        a = int(m.group(1)) if m.group(1) else max(0, size - int(m.group(2) or 0))
        b = int(m.group(2)) if m.group(1) and m.group(2) else size - 1
        if a >= size:
            self.send_error(416)
            return None
        b = min(b, size - 1)
        f = open(path, "rb")
        f.seek(a)
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(path))
        self.send_header("Content-Range", f"bytes {a}-{b}/{size}")
        self.send_header("Content-Length", str(b - a + 1))
        self.send_header("Accept-Ranges", "bytes")
        self.end_headers()
        self._remaining = b - a + 1
        return f

    def end_headers(self):
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def copyfile(self, source, outputfile):
        left = getattr(self, "_remaining", None)
        if left is None:
            return super().copyfile(source, outputfile)
        while left > 0:
            chunk = source.read(min(65536, left))
            if not chunk:
                break
            try:
                outputfile.write(chunk)
            except (BrokenPipeError, ConnectionResetError):
                break
            left -= len(chunk)
        self._remaining = None

    def log_message(self, *a):  # quiet
        pass


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=".")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--open", help="page to open in the browser once serving, e.g. effect-library/gallery.html")
    ap.add_argument("--detach", action="store_true", help="run on its own and return right away")
    ap.add_argument("--idle-exit", type=float, default=7200, help="stop after this many idle seconds (0 = never)")
    a = ap.parse_args()
    # Reuse a server already running for this folder (one per folder, so they don't pile up).
    import hashlib
    import urllib.request
    home = Path(os.environ.get("EFFECT_CLONER_HOME") or Path.home() / ".effect-cloner").expanduser()
    root = os.path.realpath(a.dir)
    portfile = home / f"serve-{hashlib.sha1(root.encode()).hexdigest()[:10]}.port"
    if portfile.exists():
        try:
            old = int(portfile.read_text())
            urllib.request.urlopen(f"http://127.0.0.1:{old}/", timeout=2).close()
            print(f"already serving {root} at http://127.0.0.1:{old}/", flush=True)
            if a.open:
                url = f"http://127.0.0.1:{old}/{a.open.lstrip('/')}"
                print(f"open {url}", flush=True)
                import webbrowser
                webbrowser.open(url)
            return
        except Exception:  # noqa: BLE001
            pass
    if a.detach:
        import subprocess
        import sys
        import time
        home.mkdir(parents=True, exist_ok=True)
        portfile.unlink(missing_ok=True)
        args = [sys.executable, os.path.abspath(__file__), "--dir", root, "--port", str(a.port), "--idle-exit", str(a.idle_exit)]
        with open(home / "serve.log", "ab") as log:
            subprocess.Popen(args, stdout=log, stderr=log, stdin=subprocess.DEVNULL, start_new_session=True, close_fds=True)
        for _ in range(100):
            if portfile.exists():
                break
            time.sleep(0.1)
        if not portfile.exists():
            raise SystemExit(f"[serve] the server didn't start. See {home / 'serve.log'}")
        port = int(portfile.read_text())
        print(f"serving {root} at http://127.0.0.1:{port}/ (runs on its own, stops after {a.idle_exit / 3600:g} idle hours)", flush=True)
        if a.open:
            url = f"http://127.0.0.1:{port}/{a.open.lstrip('/')}"
            print(f"open {url}", flush=True)
            import webbrowser
            webbrowser.open(url)
        return
    httpd = None
    for port in range(a.port, a.port + 20):
        try:
            httpd = ThreadingHTTPServer(("127.0.0.1", port), partial(RangeHandler, directory=a.dir))
            break
        except OSError:
            continue
    if httpd is None:
        raise SystemExit(f"[serve] ports {a.port} to {a.port + 19} are all busy")
    home.mkdir(parents=True, exist_ok=True)
    portfile.write_text(str(port))
    print(f"serving {root} at http://127.0.0.1:{port}/", flush=True)
    if a.open:
        url = f"http://127.0.0.1:{port}/{a.open.lstrip('/')}"
        print(f"open {url}", flush=True)
        import webbrowser
        webbrowser.open(url)
    if a.idle_exit > 0:
        import threading
        import time
        RangeHandler.last = time.time()
        orig = RangeHandler.send_head
        def send_head(self):  # noqa: ANN001
            RangeHandler.last = time.time()
            return orig(self)
        RangeHandler.send_head = send_head
        def watch():
            while time.time() - RangeHandler.last < a.idle_exit:
                time.sleep(30)
            portfile.unlink(missing_ok=True)
            httpd.shutdown()
        threading.Thread(target=watch, daemon=True).start()
    httpd.serve_forever()


if __name__ == "__main__":
    main()
