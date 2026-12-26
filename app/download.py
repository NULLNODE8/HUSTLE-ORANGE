"""Download just enough video for subtitle OCR: 480p/30fps, video-only.

Fallback chain (in order; each step only runs if the previous failed):
  1. innertube -- self-written downloader (stdlib only): asks YouTube's
     Innertube player API as a few first-party clients (ANDROID,
     VISIONOS, IOS, ANDROID_VR) with a visitorData token, picks a
     plain-URL adaptive format (no signature descrambling), and streams
     it with Range requests (resumable via a .part file).
  2. yt-dlp -- only if already installed on this machine (PATH or
     ``python -m yt_dlp``); never imported, never auto-installed, not in
     requirements.txt. Called as an external tool with the same format
     conditions (<=480p, fps<=30 preferred, video-only, mp4).
  3. browser -- headless system Chromium/Chrome driven by a self-written
     CDP client (stdlib only, incl. a minimal WebSocket client; no
     Playwright/Puppeteer). The browser engine is the system's; only the
     control layer is ours. It opens the watch page, intercepts the
     googlevideo stream URLs the player itself requests, then downloads
     the best <=480p video-only stream and remuxes to mp4 with ffmpeg.
     If no Chrome/Chromium is installed this fallback is unavailable
     (doctor reports it; the mainline is unaffected).

Every attempt is recorded: success reports which method worked, total
failure raises with each method's reason. Honest limits: bot gates
(LOGIN_REQUIRED / "sign in to confirm you're not a bot"), age/region
gates and signature-only formats can defeat all three; that is reported
per method instead of pretending to succeed.

Usage (prefer the unified CLI; this file stays as library/back-compat):
  python app/cli.py download <youtube-url> <out.mp4> --json
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import shutil
import socket
import ssl
import struct
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

API_KEY = "AIzaSyAO_FJ2SlqU8Q4STEHLGCilw_Y9_11qcW8"
WEB_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
          "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")

CLIENTS = [
    ("ANDROID", "3",
     {"clientName": "ANDROID", "clientVersion": "20.10.38",
      "androidSdkVersion": 34, "osName": "Android", "osVersion": "14",
      "hl": "en", "gl": "US"},
     "com.google.android.youtube/20.10.38 (Linux; U; Android 14) gzip"),
    ("VISIONOS", "101",
     {"clientName": "VISIONOS", "clientVersion": "1.02",
      "deviceMake": "Apple", "deviceModel": "RealityDevice14,1",
      "osName": "visionOS", "osVersion": "2.0", "hl": "en", "gl": "US"},
     "com.google.visionos.youtube/1.02 (RealityDevice14,1; U; "
     "CPU visionOS 2_0 like Mac OS X)"),
    ("IOS", "5",
     {"clientName": "IOS", "clientVersion": "20.10.4",
      "deviceMake": "Apple", "deviceModel": "iPhone16,2",
      "osName": "iPhone", "osVersion": "18.1.0.22B83",
      "hl": "en", "gl": "US"},
     "com.google.ios.youtube/20.10.4 (iPhone16,2; U; "
     "CPU iOS 18_1_0 like Mac OS X;)"),
    ("ANDROID_VR", "28",
     {"clientName": "ANDROID_VR", "clientVersion": "1.60.19",
      "deviceMake": "Oculus", "deviceModel": "Quest 3",
      "androidSdkVersion": 32, "osName": "Android", "osVersion": "12",
      "hl": "en", "gl": "US"},
     "com.google.android.apps.youtube.vr.oculus/1.60.19 (Linux; U; "
     "Android 12L; Quest 3 Build/SQ3A.220605.009.A1) gzip"),
]

METHODS = ("innertube", "yt-dlp", "browser")


class DownloadError(RuntimeError):
    """Download failure; ``attempts`` lists each method tried and why
    it failed: [{"method": name, "ok": bool, "error": str|None}]."""

    def __init__(self, message, attempts=None):
        super().__init__(message)
        self.attempts = attempts or []


def video_id_from_url(url: str) -> str:
    m = re.search(r"(?:youtu\.be/|youtube\.com/(?:watch\?v=|shorts/|live/|embed/))"
                  r"([A-Za-z0-9_-]{6,})", url)
    if m:
        return m.group(1)
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", url.strip()):
        return url.strip()
    raise DownloadError(f"cannot parse a YouTube video id from: {url}")


def _ctx(no_check: bool):
    return ssl._create_unverified_context() if no_check else None


# ------------------------------------------------------- method 1: innertube
def fetch_visitor_data(no_check: bool = False) -> str | None:
    """visitorData token; without it clients answer LOGIN_REQUIRED."""
    try:
        req = urllib.request.Request(
            "https://www.youtube.com/sw.js_data",
            headers={"User-Agent": WEB_UA})
        with urllib.request.urlopen(req, timeout=30,
                                    context=_ctx(no_check)) as r:
            txt = r.read().decode("utf-8", "ignore")
        data = json.loads(txt[4:] if txt.startswith(")]}'") else txt)
        return data[0][2][0][0][13]
    except Exception:
        return None


def _player(video_id, client, visitor, no_check):
    _name, cid, fields, ua = client
    c = dict(fields)
    headers = {"Content-Type": "application/json", "User-Agent": ua,
               "X-YouTube-Client-Name": cid,
               "X-YouTube-Client-Version": fields["clientVersion"]}
    if visitor:
        c["visitorData"] = visitor
        headers["X-Goog-Visitor-Id"] = visitor
    body = json.dumps({"context": {"client": c}, "videoId": video_id,
                       "contentCheckOk": True,
                       "racyCheckOk": True}).encode()
    req = urllib.request.Request(
        f"https://www.youtube.com/youtubei/v1/player"
        f"?prettyPrint=false&key={API_KEY}", data=body, headers=headers)
    with urllib.request.urlopen(req, timeout=30,
                                context=_ctx(no_check)) as r:
        return json.load(r)


def pick_format(formats, height=480, max_fps=30):
    """Best plain-URL video format: under height cap, video-only,
    fps cap preferred, mp4 preferred, then height/bitrate."""
    plain = [f for f in formats if f.get("url")
             and str(f.get("mimeType", "")).startswith("video/")]
    if not plain:
        return None
    under = [f for f in plain if (f.get("height") or 9999) <= height]
    pool = under or plain

    # highest height tier under the cap, then fps cap, video-only,
    # then smallest file (lowest bitrate) -- OCR does not need bitrate
    top = max(min(f.get("height") or 0, height) for f in pool)
    pool = [f for f in pool
            if min(f.get("height") or 0, height) == top]

    def score(f):
        return (1 if (f.get("fps") or 0) <= max_fps else 0,
                0 if f.get("audioQuality") else 1,
                -(f.get("bitrate") or 0))

    return max(pool, key=score)


def resolve_candidates(url, height=480, no_check=False):
    """Return ([(format, client_name, title), ...], reasons).

    Every client that yields a plain-URL format is a candidate, in
    preference order (VISIONOS first: measured 2026-12-26 it is the
    client whose stream URLs still honour deep Range requests;
    ANDROID/IOS URLs answer 403 beyond the first chunk, ANDROID_VR
    may return no format at all). The caller must try streaming each
    candidate: a format listing OK does not mean the stream works.
    """
    vid = video_id_from_url(url)
    visitor = fetch_visitor_data(no_check)
    reasons = []
    candidates = []
    for client in sorted(CLIENTS, key=lambda c: c[0] != "VISIONOS"):
        try:
            data = _player(vid, client, visitor, no_check)
        except urllib.error.HTTPError as e:
            reasons.append(f"{client[0]}: HTTP {e.code}")
            continue
        except Exception as e:
            reasons.append(f"{client[0]}: {e}")
            continue
        status = data.get("playabilityStatus", {})
        sd = data.get("streamingData", {})
        formats = sd.get("adaptiveFormats", []) + sd.get("formats", [])
        fmt = pick_format(formats, height)
        if fmt:
            candidates.append((fmt, client[0], data.get(
                "videoDetails", {}).get("title", "")))
        elif formats and all(not f.get("url") for f in formats):
            reasons.append(f"{client[0]}: formats need signature "
                           "descrambling (no plain URL)")
        else:
            reasons.append(f"{client[0]}: {status.get('status', '?')} "
                           f"{status.get('reason', '')}".strip())
    return candidates, reasons


def resolve(url, height=480, no_check=False):
    """Return (format, client_name, title) or raise with reasons."""
    candidates, reasons = resolve_candidates(url, height, no_check)
    if candidates:
        return candidates[0]
    raise DownloadError(
        "no downloadable format (bot gate / age or region gate / "
        "signature-only formats). Per client: " + "; ".join(reasons))


def _stream(fmt_url, out, ua, no_check, expected):
    part = out + ".part"
    done = os.path.getsize(part) if os.path.exists(part) else 0
    if expected and done >= expected:
        os.replace(part, out)
        return
    chunk = 10 * 1024 * 1024
    total = expected
    with open(part, "ab") as fh:
        while True:
            req = urllib.request.Request(
                fmt_url, headers={"User-Agent": ua,
                                  "Range": f"bytes={done}-{done+chunk-1}"})
            try:
                with urllib.request.urlopen(
                        req, timeout=60, context=_ctx(no_check)) as r:
                    if done and getattr(r, "status", 206) == 200:
                        raise DownloadError(
                            "server ignored Range request on resume")
                    data = r.read()
                    m = re.search(r"/(\d+)$",
                                  r.headers.get("Content-Range", ""))
                    if m:
                        total = int(m.group(1))
            except urllib.error.HTTPError as e:
                if e.code == 416 and done:
                    break
                raise DownloadError(f"stream download HTTP {e.code}")
            if not data:
                break
            fh.write(data)
            done += len(data)
            if total and done >= total:
                break
            if len(data) < chunk and not total:
                break
    if expected and os.path.getsize(part) < expected:
        raise DownloadError(
            f"incomplete download: {os.path.getsize(part)}/{expected} "
            "bytes (rerun to resume from .part)")
    os.replace(part, out)


def _trim_section(path, section):
    m = re.fullmatch(r"(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)", section.strip())
    if not m:
        raise DownloadError(f"bad section '{section}', want like 0-180")
    dur = str(float(m.group(2)) - float(m.group(1)))
    tmp = path + ".trim.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", m.group(1),
                    "-i", path, "-t", dur, "-c", "copy", tmp], check=True)
    os.replace(tmp, path)


def _remux_to_mp4(path):
    tmp = path + ".remux.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path,
                    "-c", "copy", tmp], check=True)
    os.replace(tmp, path)


def _download_innertube(url, out, height=480, section=None,
                        no_check_certificates=False):
    # Try every client candidate: listing a format is not proof the
    # stream works (ANDROID/IOS URLs 403 on deep ranges since the
    # PO-token gate; VISIONOS still honours them). A failed stream
    # must fall through to the next client, not fail method 1.
    candidates, reasons = resolve_candidates(
        url, height, no_check_certificates)
    if not candidates:
        raise DownloadError(
            "no downloadable format (bot gate / age or region gate / "
            "signature-only formats). Per client: " + "; ".join(reasons))
    errors = list(reasons)
    for fmt, client_name, _title in candidates:
        ua = next(c[3] for c in CLIENTS if c[0] == client_name)
        expected = None
        if fmt.get("contentLength"):
            try:
                expected = int(fmt["contentLength"])
            except ValueError:
                pass
        # .part belongs to the previous candidate's itag/size; a
        # different client means a different stream, never resume it.
        part = out + ".part"
        if os.path.exists(part):
            os.remove(part)
        try:
            _stream(fmt["url"], out, ua, no_check_certificates, expected)
        except Exception as e:
            errors.append(f"{client_name}: stream {e}")
            continue
        if "webm" in str(fmt.get("mimeType", "")):
            _remux_to_mp4(out)
        if section:
            _trim_section(out, section)
        return out
    raise DownloadError(
        "all innertube clients failed to stream. Per client: "
        + "; ".join(errors))


# ---------------------------------------------------------- method 2: yt-dlp
def find_ytdlp():
    """Command prefix for an already-installed yt-dlp, or None.

    External tool only: never imported, never auto-installed. Checks
    PATH first, then whether this interpreter can run ``-m yt_dlp``
    (e.g. installed in the project .venv)."""
    exe = shutil.which("yt-dlp")
    if exe:
        return [exe]
    try:
        p = subprocess.run([sys.executable, "-m", "yt_dlp", "--version"],
                           capture_output=True, text=True, timeout=15)
        if p.returncode == 0:
            return [sys.executable, "-m", "yt_dlp"]
    except Exception:
        pass
    return None


def format_selector(height: int = 480, max_fps: int = 30) -> str:
    # Same conditions as the old yt-dlp downloader: video-only, cap
    # height, prefer fps<=30 (we sample at 2fps), prefer mp4, then
    # relax fps, then container.
    return (f"bv*[height<={height}][fps<={max_fps}][ext=mp4]"
            f"/bv*[height<={height}][fps<={max_fps}]"
            f"/bv*[height<={height}][ext=mp4]"
            f"/bv*[height<={height}]/b[height<={height}]")


def _download_ytdlp(url, out, height=480, section=None,
                    no_check_certificates=False):
    cmd_prefix = find_ytdlp()
    if not cmd_prefix:
        raise DownloadError(
            "yt-dlp not installed (optional fallback; install it "
            "yourself to enable, e.g. pip install yt-dlp)")
    cmd = cmd_prefix + ["--no-playlist", "--no-progress",
                        "-f", format_selector(height),
                        "--merge-output-format", "mp4",
                        "-o", out]
    if no_check_certificates:
        cmd.append("--no-check-certificates")
    if section:
        cmd += ["--download-sections", f"*{section}",
                "--force-keyframes-at-cuts"]
    cmd.append(url)
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        tail = (p.stderr or p.stdout or "").strip().splitlines()
        raise DownloadError(
            "yt-dlp failed: " + (tail[-1][:300] if tail
                                  else f"exit {p.returncode}"))
    if not os.path.exists(out):
        # yt-dlp may have appended a different extension
        base, _ = os.path.splitext(out)
        for ext in (".mp4", ".webm", ".mkv"):
            if os.path.exists(base + ext):
                if ext != ".mp4":
                    _remux_to_mp4(base + ext)
                os.replace(base + ext, out)
                break
    if not os.path.exists(out) or os.path.getsize(out) == 0:
        raise DownloadError("yt-dlp finished but output file missing/empty")
    return out


# --------------------------------------------------------- method 3: browser
# itag -> (height, fps, container, video_only). Only well-known VOD
# itags; unknown itags are ignored rather than guessed.
ITAG_INFO = {
    160: (144, 30, "mp4", True), 133: (240, 30, "mp4", True),
    134: (360, 30, "mp4", True), 135: (480, 30, "mp4", True),
    136: (720, 30, "mp4", True), 137: (1080, 30, "mp4", True),
    298: (720, 60, "mp4", True), 299: (1080, 60, "mp4", True),
    278: (144, 30, "webm", True), 242: (240, 30, "webm", True),
    243: (360, 30, "webm", True), 244: (480, 30, "webm", True),
    247: (720, 30, "webm", True), 248: (1080, 30, "webm", True),
    302: (720, 60, "webm", True), 303: (1080, 60, "webm", True),
    394: (144, 30, "mp4", True), 395: (240, 30, "mp4", True),
    396: (360, 30, "mp4", True), 397: (480, 30, "mp4", True),
    398: (720, 30, "mp4", True), 399: (1080, 30, "mp4", True),
    18: (360, 30, "mp4", False), 22: (720, 30, "mp4", False),
}

_BROWSER_NAMES = ("google-chrome", "google-chrome-stable", "chromium",
                  "chromium-browser", "chrome")
_BROWSER_PATHS = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
)


def find_browser():
    """Path to a system Chrome/Chromium, or None.

    The engine is the system's browser; we only drive it via CDP.
    ``HUSTLE_ORANGE_BROWSER`` overrides the search (explicit path)."""
    override = os.environ.get("HUSTLE_ORANGE_BROWSER")
    if override:
        return override if os.path.isfile(override) else None
    for name in _BROWSER_NAMES:
        exe = shutil.which(name)
        if exe:
            return exe
    for path in _BROWSER_PATHS:
        if os.path.isfile(path):
            return path
    if os.name == "nt":
        for root in (os.environ.get("ProgramFiles", ""),
                     os.environ.get("ProgramFiles(x86)", ""),
                     os.environ.get("LocalAppData", "")):
            if root:
                cand = os.path.join(root, "Google", "Chrome",
                                    "Application", "chrome.exe")
                if os.path.isfile(cand):
                    return cand
    return None


def clean_stream_url(url: str) -> str:
    """Drop per-request params (range/sq/...) from an intercepted
    googlevideo URL so it addresses the whole file again."""
    parts = urllib.parse.urlparse(url)
    keep = [(k, v) for k, v in urllib.parse.parse_qsl(parts.query)
            if k not in ("range", "sq", "rbuf", "rn", "alr")]
    return urllib.parse.urlunparse(
        parts._replace(query=urllib.parse.urlencode(keep)))


def pick_stream_url(streams, height=480, max_fps=30):
    """streams: {itag:int -> url}. Return (itag, url, info) for the
    best <=height video-only stream (fps cap and mp4 preferred), or
    None if nothing known fits."""
    known = [(itag, url, ITAG_INFO[itag]) for itag, url in streams.items()
             if itag in ITAG_INFO]
    if not known:
        return None
    under = [k for k in known if k[2][0] <= height]
    pool = under or known
    top = max(min(k[2][0], height) for k in pool)
    pool = [k for k in pool if min(k[2][0], height) == top]

    def score(k):
        _itag, _url, (h, fps, container, video_only) = k
        return (1 if fps <= max_fps else 0,
                1 if video_only else 0,
                1 if container == "mp4" else 0)

    return max(pool, key=score)


class _CdpWs:
    """Minimal WebSocket client for CDP (stdlib has none).

    Just enough of RFC 6455 for a local DevTools socket: client frames
    masked, server frames unmasked, fragmentation, ping/pong."""

    def __init__(self, url, timeout=10):
        u = urllib.parse.urlparse(url)
        self.sock = socket.create_connection((u.hostname, u.port),
                                             timeout=timeout)
        key = base64.b64encode(os.urandom(16)).decode()
        path = u.path + (f"?{u.query}" if u.query else "")
        req = (f"GET {path} HTTP/1.1\r\nHost: {u.hostname}:{u.port}\r\n"
               "Upgrade: websocket\r\nConnection: Upgrade\r\n"
               f"Sec-WebSocket-Key: {key}\r\n"
               "Sec-WebSocket-Version: 13\r\n\r\n")
        self.sock.sendall(req.encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise DownloadError("CDP websocket handshake failed")
            buf += chunk
        head, self._buf = buf.split(b"\r\n\r\n", 1)
        if b" 101" not in head.split(b"\r\n")[0]:
            raise DownloadError(
                f"CDP websocket handshake rejected: "
                f"{head.splitlines()[0].decode('utf-8', 'ignore')}")
        self._id = 0

    def _read(self, n):
        while len(self._buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise DownloadError("CDP websocket closed")
            self._buf += chunk
        out, self._buf = self._buf[:n], self._buf[n:]
        return out

    def _send_frame(self, opcode, data: bytes):
        mask = os.urandom(4)
        ln = len(data)
        hdr = bytearray([0x80 | opcode])
        if ln < 126:
            hdr.append(0x80 | ln)
        elif ln < 65536:
            hdr += bytes([0x80 | 126]) + struct.pack(">H", ln)
        else:
            hdr += bytes([0x80 | 127]) + struct.pack(">Q", ln)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
        self.sock.sendall(bytes(hdr) + mask + masked)

    def call(self, method, params=None):
        self._id += 1
        self._send_frame(0x1, json.dumps(
            {"id": self._id, "method": method,
             "params": params or {}}).encode())
        return self._id

    def recv(self):
        """Next text message as dict. Raises socket.timeout on idle."""
        payload = b""
        while True:
            b0, b1 = self._read(2)
            fin, opcode = b0 & 0x80, b0 & 0x0F
            ln = b1 & 0x7F
            if ln == 126:
                ln = struct.unpack(">H", self._read(2))[0]
            elif ln == 127:
                ln = struct.unpack(">Q", self._read(8))[0]
            data = self._read(ln) if ln else b""
            if opcode == 0x9:      # ping -> pong
                self._send_frame(0xA, data)
                continue
            if opcode == 0x8:
                raise DownloadError("CDP websocket closed by browser")
            payload += data
            if fin:
                return json.loads(payload.decode("utf-8", "ignore"))

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


def _launch_browser(browser, no_check_certificates=False):
    """Start headless Chromium with CDP on an ephemeral port.
    Returns (proc, ws_url, profile_dir)."""
    profile = tempfile.mkdtemp(prefix="hustle-orange-browser-")
    base = [browser, "--disable-gpu", "--disable-dev-shm-usage",
            "--mute-audio", "--no-first-run", "--no-default-browser-check",
            "--autoplay-policy=no-user-gesture-required",
            "--remote-debugging-port=0",
            f"--user-data-dir={profile}", f"--user-agent={WEB_UA}"]
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        base.append("--no-sandbox")   # root in containers only
    if no_check_certificates:
        base.append("--ignore-certificate-errors")
    last_err = ""
    for headless in ("--headless=new", "--headless"):
        log = tempfile.TemporaryFile()
        proc = subprocess.Popen(base + [headless, "about:blank"],
                                stdout=log, stderr=log)
        deadline = time.time() + 15
        port = None
        while time.time() < deadline:
            log.seek(0)
            m = re.search(rb"DevTools listening on ws://127\.0\.0\.1:(\d+)/",
                          log.read())
            if m:
                port = int(m.group(1))
                break
            if proc.poll() is not None:
                break
            time.sleep(0.2)
        if port:
            try:
                with urllib.request.urlopen(
                        f"http://127.0.0.1:{port}/json/list",
                        timeout=10) as r:
                    targets = json.load(r)
                page = next(t for t in targets if t.get("type") == "page")
                return proc, page["webSocketDebuggerUrl"], profile
            except Exception as e:
                last_err = str(e)
        else:
            log.seek(0)
            last_err = log.read().decode("utf-8", "ignore")[-300:].strip()
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        log.close()
    shutil.rmtree(profile, ignore_errors=True)
    raise DownloadError(f"headless browser did not start: {last_err}")


def _browser_intercept_streams(browser, page_url, height=480,
                               no_check_certificates=False, wait_sec=35):
    """Open page_url headless, collect googlevideo stream URLs the
    player requests. Returns ({itag: url}, page_text_for_diagnosis)."""
    proc, ws_url, profile = _launch_browser(browser, no_check_certificates)
    streams: dict[int, str] = {}
    page_text = ""
    try:
        ws = _CdpWs(ws_url)
        try:
            ws.call("Network.enable")
            ws.call("Page.enable")
            # consent-wall bypass cookie (EU); harmless elsewhere
            ws.call("Network.setCookie", {
                "name": "SOCS",
                "value": "CAESEwgDEgk0ODE3Nzk3MjQaAmVuIAEaBgiA_LyaBg",
                "domain": ".youtube.com", "path": "/"})
            ws.call("Page.navigate", {"url": page_url})
            deadline = time.time() + wait_sec
            suitable_since = None
            ws.sock.settimeout(2)
            while time.time() < deadline:
                try:
                    msg = ws.recv()
                except (socket.timeout, TimeoutError):
                    msg = None
                if msg:
                    method = msg.get("method")
                    if method == "Network.requestWillBeSent":
                        req_url = msg["params"]["request"]["url"]
                        if "googlevideo.com/videoplayback" in req_url:
                            q = urllib.parse.parse_qs(
                                urllib.parse.urlparse(req_url).query)
                            try:
                                itag = int(q["itag"][0])
                            except (KeyError, ValueError):
                                continue
                            streams.setdefault(itag, req_url)
                    elif method == "Page.loadEventFired":
                        ws.call("Runtime.evaluate", {
                            "expression": "document.querySelector('video')"
                                          "?.play()",
                            "returnByValue": True})
                if pick_stream_url(streams, height):
                    if suitable_since is None:
                        suitable_since = time.time()
                    elif time.time() - suitable_since > 4:
                        break   # player settled; higher tier had its chance
            if not streams:
                # diagnose: bot wall / login wall / consent / dead page
                mid = ws.call("Runtime.evaluate", {
                    "expression": "document.title + ' ' + "
                                  "(document.body?.innerText || '')"
                                  ".slice(0, 500)",
                    "returnByValue": True})
                ws.sock.settimeout(5)
                try:
                    while True:
                        msg = ws.recv()
                        if msg.get("id") == mid:
                            page_text = (msg.get("result", {})
                                         .get("result", {})
                                         .get("value", "") or "")
                            break
                except Exception:
                    pass
        finally:
            ws.close()
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        shutil.rmtree(profile, ignore_errors=True)
    return streams, page_text


def _download_browser(url, out, height=480, section=None,
                      no_check_certificates=False):
    browser = find_browser()
    if not browser:
        raise DownloadError(
            "no system Chrome/Chromium found (optional fallback; "
            "install Chrome/Chromium or set HUSTLE_ORANGE_BROWSER)")
    vid = video_id_from_url(url)
    streams, page_text = _browser_intercept_streams(
        browser, f"https://www.youtube.com/watch?v={vid}",
        height=height, no_check_certificates=no_check_certificates)
    if not streams:
        hint = ""
        low = page_text.lower()
        if "not a bot" in low or "sign in" in low:
            hint = " (bot/login wall: page asks to sign in)"
        elif "consent" in low or "before you continue" in low:
            hint = " (consent wall)"
        elif not page_text.strip():
            hint = " (page did not load; network/proxy?)"
        raise DownloadError(
            f"browser intercepted no googlevideo stream{hint}")
    picked = pick_stream_url(streams, height)
    if not picked:
        raise DownloadError(
            "browser intercepted streams but no known itag fits "
            f"<={height}p (saw itags {sorted(streams)})")
    itag, stream_url, (_h, _fps, container, _vo) = picked
    stream_url = clean_stream_url(stream_url)
    try:
        _stream(stream_url, out, WEB_UA, no_check_certificates, None)
    except Exception as stream_err:
        # ffmpeg as the downloader of last resort within this method
        p = subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-user_agent", WEB_UA,
             "-i", stream_url, "-c", "copy", out],
            capture_output=True, text=True)
        if p.returncode != 0 or not os.path.exists(out) \
                or os.path.getsize(out) == 0:
            raise DownloadError(
                f"browser stream itag {itag} download failed: "
                f"{stream_err}; ffmpeg: "
                f"{(p.stderr or '').strip()[-200:]}")
    if container == "webm":
        _remux_to_mp4(out)
    if section:
        _trim_section(out, section)
    return out


# ------------------------------------------------------------------ chain
_CHAIN = (("innertube", _download_innertube),
          ("yt-dlp", _download_ytdlp),
          ("browser", _download_browser))


def download_with_report(url, out, height=480, section=None,
                         no_check_certificates=False, _chain=None):
    """Download via the fallback chain. Returns
    {"path", "method", "attempts"}; raises DownloadError with
    ``attempts`` when every method fails."""
    # validate the id up front: a bad URL is not a per-method failure
    video_id_from_url(url)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    attempts = []
    for i, (name, fn) in enumerate(_chain or _CHAIN):
        if i:
            # clear the previous method's partials so the next tool
            # does not trip over them (yt-dlp shares the .part suffix)
            for suffix in ("", ".part", ".remux.mp4", ".trim.mp4"):
                try:
                    os.remove(out + suffix)
                except OSError:
                    pass
        try:
            path = fn(url, out, height=height, section=section,
                      no_check_certificates=no_check_certificates)
        except Exception as e:
            attempts.append({"method": name, "ok": False,
                             "error": str(e)})
            continue
        attempts.append({"method": name, "ok": True, "error": None})
        return {"path": path, "method": name, "attempts": attempts}
    detail = "; ".join(f"{a['method']}: {a['error']}" for a in attempts)
    raise DownloadError(
        f"all download methods failed ({len(attempts)} tried). {detail}",
        attempts=attempts)


def download(url, out, height=480, section=None,
             no_check_certificates=False):
    """Download `url` to `out` (video-only, <=height). Returns out path.
    Tries innertube, then yt-dlp (if installed), then headless browser."""
    return download_with_report(
        url, out, height=height, section=section,
        no_check_certificates=no_check_certificates)["path"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("out")
    ap.add_argument("--height", type=int, default=480)
    ap.add_argument("--section", default=None,
                    help="time range like 0-180 (seconds), testing only")
    args = ap.parse_args()
    report = download_with_report(args.url, args.out, height=args.height,
                                  section=args.section)
    path = report["path"]
    print(f"downloaded {path} ({os.path.getsize(path)/1e6:.1f} MB, "
          f"<={args.height}p, prefer fps<=30, no audio, "
          f"method={report['method']})")


if __name__ == "__main__":
    main()
