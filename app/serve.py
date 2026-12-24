"""Local server for the player page (avoids YouTube error 153 on file://).

The player page embeds YouTube via IFrame API; opening it by double-click
(file://) gets blocked by YouTube (error 153, black stage). Serving the
folder over http://localhost fixes it. This module is what
``cli.py serve <播放頁.html>`` runs so the agent does it directly instead
of telling the user to type ``python3 -m http.server``.

Safety: binds 127.0.0.1 only, serves only the player file's own folder,
path traversal outside that folder is refused, directory listing is off.
"""
from __future__ import annotations

import http.server
import os
import sys
import urllib.parse
import webbrowser

from i18n import t


class PlayerHandler(http.server.SimpleHTTPRequestHandler):
    """Serve files under root_dir only; '/' redirects to the player page."""

    root_dir = "."
    player_name = ""

    def translate_path(self, path: str) -> str:
        # Strip query/fragment, unquote, then confine to root_dir.
        raw = urllib.parse.unquote(urllib.parse.urlsplit(path).path)
        parts = [p for p in raw.split("/") if p not in ("", ".", "..")]
        full = os.path.join(self.root_dir, *parts) if parts else self.root_dir
        root = os.path.abspath(self.root_dir)
        full = os.path.abspath(full)
        if full != root and os.path.commonpath([full, root]) != root:
            return os.path.join(root, "__forbidden__")
        return full

    def do_GET(self):  # noqa: N802 (http.server API)
        raw = urllib.parse.urlsplit(self.path).path
        if raw in ("", "/"):
            self.send_response(302)
            self.send_header(
                "Location", "/" + urllib.parse.quote(self.player_name))
            self.end_headers()
            return
        super().do_GET()

    def list_directory(self, path):  # no listing: only named files
        self.send_error(403, "directory listing disabled")
        return None

    def log_message(self, fmt, *args):
        print(f"[serve] {fmt % args}", file=sys.stderr, flush=True)


def make_server(file_path: str, port: int = 8000, tries: int = 50,
                lang: str = "zh"):
    """Bind 127.0.0.1 starting at port, walking up while occupied.

    Returns (httpd, url). Raises FileNotFoundError / OSError with a clear
    message; the CLI layer turns those into exit codes.
    """
    file_path = os.path.abspath(file_path)
    if not os.path.isfile(file_path):
        raise FileNotFoundError(t(lang, "player_missing", path=file_path))
    root = os.path.dirname(file_path)
    name = os.path.basename(file_path)

    handler = type("BoundPlayerHandler", (PlayerHandler,),
                   {"root_dir": root, "player_name": name})
    last_err: OSError | None = None
    for candidate in range(port, port + tries):
        try:
            httpd = http.server.ThreadingHTTPServer(
                ("127.0.0.1", candidate), handler)
        except OSError as e:
            last_err = e
            continue
        url = (f"http://localhost:{candidate}/"
               f"{urllib.parse.quote(name)}")
        return httpd, url
    raise OSError(t(lang, "ports_busy", lo=port, hi=port + tries - 1,
                    err=last_err))


def serve(file_path: str, port: int = 8000, open_browser: bool = False,
          on_ready=None, lang: str = "zh") -> str:
    """Serve until Ctrl+C. on_ready(url) fires once bound (CLI prints JSON).

    Returns the URL after a clean Ctrl+C shutdown.
    """
    httpd, url = make_server(file_path, port, lang=lang)
    if on_ready is not None:
        on_ready(url)
    if open_browser:
        webbrowser.open(url)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print(t(lang, "serve_stopped"), file=sys.stderr, flush=True)
    finally:
        httpd.server_close()
    return url
