"""Offline pipeline: video -> sampled strip frames -> local Korean OCR -> segments.

No upload: OCR is RapidOCR (PP-OCRv5 Korean rec model) on this machine.
Recognition-only mode on two fixed strips (dialogue / bracket caption)
measured 0.32s/frame vs 2.8s/frame with detection, same accuracy on the
a sample video. Strip geometry is relative so any resolution works.

Speedups:
- one ffmpeg pass, split filter -> both strips (was: decode video twice)
- trigger skip: white-text mask (bright + low saturation, 256x32) barely
  changed since the last OCR'd frame -> reuse its text, skip OCR
- parallel OCR workers (multiprocessing), each pinned to 1 ONNX thread
"""
from __future__ import annotations

import json
import multiprocessing as mp
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import Segment, merge_samples  # noqa: E402
from i18n import t  # noqa: E402

# (kind, x, y, w, h) relative to frame. Tuned on sample-channel burned-in subtitles:
# dialogue = large white line near bottom, caption = smaller [bracket] line above it.
STRIPS = [
    ("dialogue", 0.15, 0.845, 0.70, 0.12),
    ("caption", 0.15, 0.775, 0.70, 0.075),
]

MASK_W, MASK_H = 256, 32
MASK_DIFF_THRESHOLD = 0.01   # <1% of mask pixels changed -> same subtitle
MASK_MAX_GAP = 4             # force OCR at least every 4 sampled frames


def extract_strips(video: str, workdir: str, fps: float,
                   start: float = 0.0, duration: float | None = None,
                   strips=None) -> dict[str, list[str]]:
    """Single ffmpeg pass: fps sample once, split, crop both strips.
    strips defaults to STRIPS; calibrate + --strips overrides per channel."""
    strips = strips or STRIPS
    os.makedirs(workdir, exist_ok=True)
    labels = [f"s{i}" for i in range(len(strips))]
    split = f"[0:v]fps={fps},split={len(strips)}" + "".join(f"[{l}]" for l in labels)
    crops = ";".join(
        f"[{label}]crop=iw*{w}:ih*{h}:iw*{x}:ih*{y}[{kind}]"
        for label, (kind, x, y, w, h) in zip(labels, strips))
    cmd = ["ffmpeg", "-v", "error", "-y"]
    if start:
        cmd += ["-ss", str(start)]
    if duration:
        cmd += ["-t", str(duration)]
    cmd += ["-i", video, "-filter_complex", f"{split};{crops}"]
    for kind, *_ in strips:
        cmd += ["-map", f"[{kind}]", "-q:v", "3",
                os.path.join(workdir, f"{kind}-%05d.jpg")]
    subprocess.run(cmd, check=True)
    return {
        kind: sorted(os.path.join(workdir, f) for f in os.listdir(workdir)
                     if f.startswith(kind + "-") and f.endswith(".jpg"))
        for kind, *_ in strips
    }


def text_mask(path: str):
    """White subtitle text mask: bright, low-saturation pixels at 256x32."""
    import numpy as np
    from PIL import Image
    im = np.asarray(
        Image.open(path).convert("RGB").resize((MASK_W, MASK_H))).astype(int)
    return (im.min(axis=2) > 180) & ((im.max(axis=2) - im.min(axis=2)) < 40)


def plan_ocr(files: list[str]) -> list[int]:
    """Indices that actually need OCR. A frame is skipped when its text mask
    differs from the last OCR'd frame by <1% AND that OCR was <4 frames ago;
    skipped frames reuse the last OCR text (subtitle unchanged)."""
    chosen: list[int] = []
    last_idx = -MASK_MAX_GAP
    last_mask = None
    for i, path in enumerate(files):
        mask = text_mask(path)
        if (last_mask is not None
                and i - last_idx < MASK_MAX_GAP
                and float((mask ^ last_mask).mean()) < MASK_DIFF_THRESHOLD):
            continue
        chosen.append(i)
        last_idx = i
        last_mask = mask
    return chosen


class KoreanOCR:
    def __init__(self, threads: int = -1):
        from rapidocr import RapidOCR
        from rapidocr.utils.typings import LangRec, ModelType, OCRVersion
        params = {
            "Rec.lang_type": LangRec.KOREAN,
            "Rec.ocr_version": OCRVersion.PPOCRV5,
            "Rec.model_type": ModelType.MOBILE,
        }
        if threads > 0:
            params["Rec.intra_op_num_threads"] = threads
            params["Rec.inter_op_num_threads"] = threads
        self.engine = RapidOCR(params=params)

    def read_strip(self, path: str) -> str:
        result = self.engine(path, use_det=False, use_cls=False)
        txts = result.txts or ()
        return " ".join(t for t in txts if t).strip()


_WORKER_OCR: KoreanOCR | None = None


def _worker_init():
    global _WORKER_OCR
    _WORKER_OCR = KoreanOCR(threads=1)


def _worker_read(task: tuple[str, int, str]) -> tuple[str, int, str]:
    kind, idx, path = task
    assert _WORKER_OCR is not None
    return kind, idx, _WORKER_OCR.read_strip(path)


def default_workers() -> int:
    return max(1, min(os.cpu_count() or 1, 8))


def run(video: str, workdir: str, fps: float = 2.0,
        start: float = 0.0, duration: float | None = None,
        workers: int | None = None, trigger: bool = True,
        stats: dict | None = None, strips=None,
        progress=lambda msg: print(msg, flush=True),
        lang: str = "zh") -> list[Segment]:
    t0 = time.time()
    strips = extract_strips(video, workdir, fps, start, duration,
                            strips=strips)
    extract_sec = time.time() - t0
    n = max(len(v) for v in strips.values())
    progress(t(lang, "pipe_frames", n=n, fps=fps,
                   sec=f"{extract_sec:.1f}"))

    # Decide which frames need OCR (trigger skip), rest reuse last text.
    plans: dict[str, list[int]] = {}
    total_frames = total_ocr = 0
    for kind, files in strips.items():
        plans[kind] = plan_ocr(files) if trigger else list(range(len(files)))
        total_frames += len(files)
        total_ocr += len(plans[kind])
    skipped = total_frames - total_ocr
    progress(t(lang, "pipe_trigger", read=total_ocr, total=total_frames,
               skipped=skipped,
               ratio=f"{skipped / max(total_frames, 1):.0%}"))

    tasks = [(kind, i, strips[kind][i])
             for kind in strips for i in plans[kind]]
    workers = default_workers() if workers is None else max(1, workers)
    t1 = time.time()
    results: dict[tuple[str, int], str] = {}
    if workers > 1 and len(tasks) > 1:
        ctx = mp.get_context("spawn")
        with ctx.Pool(workers, initializer=_worker_init) as pool:
            for kind, idx, text in pool.imap_unordered(_worker_read, tasks,
                                                       chunksize=8):
                results[(kind, idx)] = text
    else:
        ocr = KoreanOCR()
        for kind, idx, path in tasks:
            results[(kind, idx)] = ocr.read_strip(path)
    ocr_sec = time.time() - t1
    progress(t(lang, "pipe_done", n=len(tasks), workers=workers,
               sec=f"{ocr_sec:.1f}"))

    samples: list[tuple[float, str, str]] = []
    for kind, files in strips.items():
        last_text = ""
        chosen = set(plans[kind])
        for i in range(len(files)):
            if i in chosen:
                last_text = results[(kind, i)]
            samples.append((start + i / fps, kind, last_text))
    samples.sort()
    segments = merge_samples(samples, interval=1.0 / fps)
    progress(t(lang, "pipe_segments", n=len(segments)))
    if stats is not None:
        stats.update({
            "frames_per_strip": n,
            "total_frames": total_frames,
            "ocr_calls": total_ocr,
            "ocr_skipped": skipped,
            "skip_ratio": skipped / max(total_frames, 1),
            "workers": workers,
            "extract_sec": extract_sec,
            "ocr_sec": ocr_sec,
            "total_sec": time.time() - t0,
            "segments": len(segments),
        })
    return segments


def save_segments(segments: list[Segment], path: str):
    data = [{"start": round(s.start, 2), "end": round(s.end, 2),
             "kind": s.kind, "text": s.text, "votes": len(s.votes)}
            for s in segments]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


def load_segments(path: str) -> list[Segment]:
    with open(path, encoding="utf-8") as f:
        return [Segment(start=d["start"], end=d["end"], text=d["text"],
                        kind=d["kind"]) for d in json.load(f)]
