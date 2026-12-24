"""Core: text normalization, segment merging, SRT/ASS writing.

Offline batch method: strip mask fingerprint -> OCR on change -> multi-frame vote,
rebuilt for offline video: sample frames, OCR each, merge consecutive
near-identical texts into timed subtitle segments.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from difflib import SequenceMatcher


@dataclass
class Segment:
    start: float
    end: float
    text: str
    kind: str = "dialogue"  # dialogue | caption
    votes: list[str] = field(default_factory=list)

    @property
    def duration(self) -> float:
        return self.end - self.start


_NOISE = re.compile(r"^[\s\W_]{0,3}$", re.UNICODE)
_TRAIL = re.compile(r"[\s\-–—→>I|]+$")


def normalize(text: str) -> str:
    text = " ".join((text or "").split())
    text = _TRAIL.sub("", text)
    return text.strip()


def is_noise(text: str) -> bool:
    t = normalize(text)
    if len(t) < 2:
        return True
    if _NOISE.match(t):
        return True
    # require at least two Hangul or latin letters
    letters = sum(1 for c in t if c.isalpha())
    return letters < 2


def similarity(a: str, b: str) -> float:
    a2 = a.replace(" ", "")
    b2 = b.replace(" ", "")
    if not a2 or not b2:
        return 0.0
    return SequenceMatcher(None, a2, b2).ratio()


def merge_samples(
    samples: list[tuple[float, str, str]],
    interval: float,
    sim_threshold: float = 0.72,
    min_duration: float = 0.75,
) -> list[Segment]:
    """samples: (time, kind, text) sorted by time, one entry per sampled frame
    per kind. Consecutive similar texts merge; segment text = most common vote
    (ties: longest). Short flicker segments are dropped."""
    segments: list[Segment] = []
    open_seg: dict[str, Segment] = {}

    def close(kind: str):
        seg = open_seg.pop(kind, None)
        if seg is None:
            return
        counts: dict[str, int] = {}
        for v in seg.votes:
            counts[v] = counts.get(v, 0) + 1
        seg.text = max(counts.items(), key=lambda kv: (kv[1], len(kv[0])))[0]
        if seg.duration >= min_duration:
            segments.append(seg)

    last_time: dict[str, float] = {}
    for t, kind, raw in samples:
        text = normalize(raw)
        seg = open_seg.get(kind)
        gap = t - last_time.get(kind, t)
        if is_noise(text):
            if seg is not None and gap > interval * 1.5:
                close(kind)
            continue
        last_time[kind] = t
        if seg is not None and similarity(seg.votes[-1], text) >= sim_threshold \
                and t - seg.end <= interval * 2.5:
            seg.end = t + interval
            seg.votes.append(text)
        else:
            close(kind)
            open_seg[kind] = Segment(start=t, end=t + interval, text=text,
                                     kind=kind, votes=[text])
    for kind in list(open_seg):
        close(kind)
    segments.sort(key=lambda s: (s.start, s.kind))
    return segments


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_srt(segments: list[Segment], path: str, texts: list[str] | None = None):
    lines = []
    for i, seg in enumerate(segments, 1):
        body = texts[i - 1] if texts else seg.text
        lines.append(f"{i}\n{srt_time(seg.start)} --> {srt_time(seg.end)}\n{body}\n")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def ass_time(t: float) -> str:
    cs = int(round(t * 100))
    h, cs = divmod(cs, 3600_00)
    m, cs = divmod(cs, 60_00)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


ASS_HEADER = """[Script Info]
Title: subtitle-ocr
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Dialogue,Microsoft JhengHei,40,&H00FFFFFF,&H000000FF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,3,1,2,40,40,86,1
Style: Caption,Microsoft JhengHei,32,&H00D8F3FF,&H000000FF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,3,1,2,40,40,132,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def write_ass(segments: list[Segment], path: str, texts: list[str] | None = None):
    """Translated line sits above the burned-in original (MarginV clears it)."""
    lines = [ASS_HEADER]
    for i, seg in enumerate(segments):
        body = (texts[i] if texts else seg.text).replace("\n", "\\N")
        style = "Caption" if seg.kind == "caption" else "Dialogue"
        lines.append(
            f"Dialogue: 0,{ass_time(seg.start)},{ass_time(seg.end)},{style},,0,0,0,,{body}"
        )
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
