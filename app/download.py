"""Download just enough video for subtitle OCR: 480p/30fps, video-only.

The pipeline samples at 2fps and only reads burned-in subtitle strips, so
audio, full resolution and 60fps are dead weight. Prefer fps<=30 (30/24/20
are all fine), fall back to any fps at the same height if none exists.
Whether 480p OCR accuracy holds is measured in README; if a channel's
subtitles are small, pass height=720.

Usage (prefer the unified CLI; this file stays as library/back-compat):
  python app/cli.py download <youtube-url> <out.mp4> --json
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys


def format_selector(height: int = 480, max_fps: int = 30) -> str:
    # video-only, cap height, prefer fps<=30 (we sample at 2fps),
    # prefer mp4 for ffmpeg friendliness, then relax fps, then container
    return (f"bv*[height<={height}][fps<={max_fps}][ext=mp4]"
            f"/bv*[height<={height}][fps<={max_fps}]"
            f"/bv*[height<={height}][ext=mp4]"
            f"/bv*[height<={height}]/b[height<={height}]")


def download(url: str, out: str, height: int = 480,
             section: str | None = None,
             no_check_certificates: bool = False) -> str:
    """Download `url` to `out` (video-only, <=height). Returns out path.
    no_check_certificates is only for environments with broken SSL
    interception; leave it off normally."""
    cmd = [sys.executable, "-m", "yt_dlp", "--no-playlist",
           "-f", format_selector(height),
           "--merge-output-format", "mp4",
           "-o", out]
    if no_check_certificates:
        cmd.append("--no-check-certificates")
    if section:
        cmd += ["--download-sections", f"*{section}",
                "--force-keyframes-at-cuts"]
    cmd.append(url)
    subprocess.run(cmd, check=True)
    if not os.path.exists(out):
        # yt-dlp may have appended a different extension
        base, _ = os.path.splitext(out)
        for ext in (".mp4", ".webm", ".mkv"):
            if os.path.exists(base + ext):
                return base + ext
        raise FileNotFoundError(f"download finished but {out} not found")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("out")
    ap.add_argument("--height", type=int, default=480)
    ap.add_argument("--section", default=None,
                    help="time range like 0-180 (seconds), testing only")
    args = ap.parse_args()
    path = download(args.url, args.out, height=args.height,
                    section=args.section)
    size_mb = os.path.getsize(path) / 1e6
    print(f"downloaded {path} ({size_mb:.1f} MB, <={args.height}p, "
          "prefer fps<=30, no audio)")


if __name__ == "__main__":
    main()
