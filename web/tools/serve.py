#!/usr/bin/env python3
"""Zero-copy local HTTP server for Blood Ouroboros C64 Demoscene Preview Website.
- Serves web/dist/ at /
- Maps /guests/*, /tools/*, /sys/* directly (read-only) to work/surge/plus/ (zero 3.4GB duplication!)
- Sends COOP/COEP headers so SharedArrayBuffer works for wasixcc guests (lua.wasm / brainfuck.wasm)
- Supports HTTP Range requests so MP4 trailer seeking works smoothly in Chrome & Safari
"""
import functools
import http.server
import mimetypes
import os
import re
import sys
from pathlib import Path

ROOT = Path("/Users/ghuntley/Documents/Codex/2026-12-27/goal-continue-blood-ouroboros-retrieve-blood")
DIST = ROOT / "web" / "dist"
SURGE = ROOT / "work" / "surge" / "plus"

mimetypes.add_type("application/wasm", ".wasm")
mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("video/mp4", ".mp4")


class OuroborosHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        if self.path.startswith(("/guests/", "/tools/", "/sys/", "/pilot4_guests/")):
            self.send_header("Cache-Control", "public, max-age=86400")
        else:
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def translate_path(self, path):
        clean = path.split("?", 1)[0].split("#", 1)[0]
        for prefix in ("/guests/", "/tools/", "/sys/"):
            if clean.startswith(prefix):
                rel = clean[len(prefix):].lstrip("/")
                target = (SURGE / prefix.strip("/") / rel).resolve()
                if str(target).startswith(str((SURGE / prefix.strip("/")).resolve())):
                    return str(target)
                return str(DIST / "__forbidden__")
        rel = clean.lstrip("/") or "index.html"
        target = (DIST / rel).resolve()
        if str(target).startswith(str(DIST.resolve())):
            return str(target)
        return str(DIST / "__forbidden__")

    def do_GET(self):
        path = self.translate_path(self.path)
        if not os.path.isfile(path):
            self.send_error(404, "File not found")
            return
        rng = self.headers.get("Range")
        file_size = os.path.getsize(path)
        ctype = self.guess_type(path)
        if rng:
            m = re.match(r"bytes=(\d*)-(\d*)", rng)
            if m:
                start = int(m.group(1)) if m.group(1) else 0
                end = int(m.group(2)) if m.group(2) else file_size - 1
                end = min(end, file_size - 1)
                if start > end or start >= file_size:
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{file_size}")
                    self.end_headers()
                    return
                length = end - start + 1
                self.send_response(206)
                self.send_header("Content-Type", ctype)
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
                self.send_header("Content-Length", str(length))
                self.end_headers()
                with open(path, "rb") as f:
                    f.seek(start)
                    remaining = length
                    while remaining > 0:
                        chunk = f.read(min(65536, remaining))
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        remaining -= len(chunk)
                return
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(file_size))
        self.end_headers()
        with open(path, "rb") as f:
            while True:
                chunk = f.read(65536)
                if not chunk:
                    break
                self.wfile.write(chunk)

    def log_message(self, format, *args):
        pass  # Keep server output quiet


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8764
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), OuroborosHandler)
    print(f"Blood Ouroboros C64 Demoscene server running at http://127.0.0.1:{port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
