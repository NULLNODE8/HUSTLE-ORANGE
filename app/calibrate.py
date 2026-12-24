"""Subtitle-strip calibration for a new channel, as one CLI step.

Default strip geometry is tuned on the sample channel. For another
channel the agent runs ``cli.py calibrate <video|YouTube連結> --at 60``:
it extracts one frame plus the same frame with the current strip boxes
drawn on it, and reports the strip coordinates. The agent looks at the
overlay image, judges whether the burned-in subtitles sit inside the
boxes, and if not passes corrected geometry to ``ocr``/``oneclick``
via ``--strips`` — no hand-run ffmpeg, no editing pipeline.py.
"""
from __future__ import annotations

import os
import subprocess

from i18n import t
from pipeline import STRIPS

# drawbox colours per strip kind (orange = dialogue, green = caption)
_COLORS = {"dialogue": "0xE89341", "caption": "0x3E9B4F"}


def parse_strips(spec: str, lang: str = "zh") -> list[tuple[str, float, float, float, float]]:
    """'dialogue:0.15,0.845,0.70,0.12;caption:0.15,0.775,0.70,0.075'
    -> [(kind, x, y, w, h), ...]. Raises ValueError with a clear message."""
    strips = []
    for part in spec.split(";"):
        part = part.strip()
        if not part:
            continue
        kind, _, nums = part.partition(":")
        kind = kind.strip()
        try:
            vals = [float(v) for v in nums.split(",")]
        except ValueError:
            raise ValueError(t(lang, "strips_format", part=part))
        if not kind or len(vals) != 4:
            raise ValueError(t(lang, "strips_format", part=part))
        x, y, w, h = vals
        if not (0 <= x < 1 and 0 <= y < 1 and 0 < w <= 1 and 0 < h <= 1
                and x + w <= 1.001 and y + h <= 1.001):
            raise ValueError(t(lang, "strips_range", part=part))
        strips.append((kind, x, y, w, h))
    if not strips:
        raise ValueError(t(lang, "strips_empty"))
    return strips


def format_strips(strips) -> str:
    return ";".join(f"{k}:{x},{y},{w},{h}" for k, x, y, w, h in strips)


def calibrate(video: str, at: float = 60.0, outdir: str = "work/calibrate",
              strips=None, lang: str = "zh") -> dict:
    """Extract frame + strip-overlay frame. Returns paths + coordinates."""
    strips = strips or STRIPS
    if not os.path.isfile(video):
        raise FileNotFoundError(t(lang, "video_missing", path=video))
    os.makedirs(outdir, exist_ok=True)
    frame = os.path.join(outdir, "frame.jpg")
    overlay = os.path.join(outdir, "frame-strips.jpg")
    base = ["ffmpeg", "-v", "error", "-y", "-ss", str(at), "-i", video,
            "-frames:v", "1", "-q:v", "3"]
    subprocess.run(base + [frame], check=True)
    boxes = ",".join(
        f"drawbox=x=iw*{x}:y=ih*{y}:w=iw*{w}:h=ih*{h}:"
        f"color={_COLORS.get(kind, 'red')}@0.9:t=4"
        for kind, x, y, w, h in strips)
    subprocess.run(base[:-2] + ["-vf", boxes, "-q:v", "3", overlay],
                   check=True)
    return {
        "frame": os.path.abspath(frame),
        "overlay": os.path.abspath(overlay),
        "at_sec": at,
        "strips": [{"kind": k, "x": x, "y": y, "w": w, "h": h}
                   for k, x, y, w, h in strips],
        "strips_spec": format_strips(strips),
        "hint": t(lang, "calibrate_hint"),
    }
