"""Translated SRT -> Chinese Tampermonkey script.

Workflow: pipeline produces Korean SRT -> user gives it to Gemini (or any
translator) -> this entry takes the translated SRT back. Timing always
comes from the original Korean SRT; only the text is swapped, so a
translator that mangles timestamps cannot break sync. Segment count must
match exactly, otherwise it stops and says by how much.

Parser tolerates common Gemini output variations: missing/reordered index
numbers, extra blank lines, '.' instead of ',' in timestamps, MM:SS
timestamps, multi-line text, <br> tags, markdown code fences.

Usage (prefer the unified CLI; this file stays as library/back-compat):
  python app/cli.py mount --ko-srt work/x.ko.srt --zh-srt translated.srt \
      --video-id VIDEO_ID --out work/x.zh.user.js --json
"""
from __future__ import annotations

import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import Segment, write_srt  # noqa: E402
from mount import write_userscript  # noqa: E402

_TS = re.compile(
    r"(?:(\d+):)?(\d{1,2}):(\d{2})[,.](\d{1,3})\s*-->\s*"
    r"(?:(\d+):)?(\d{1,2}):(\d{2})[,.](\d{1,3})")


def _ts_to_sec(h, m, s, ms) -> float:
    return int(h or 0) * 3600 + int(m) * 60 + int(s) + int(ms.ljust(3, "0")) / 1000


def parse_srt(text: str) -> list[tuple[float, float, str]]:
    """Return [(start, end, text)] tolerating translator format drift."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"^```(?:srt)?\s*$", "", text, flags=re.M)
    entries = []
    for block in re.split(r"\n\s*\n", text):
        m = _TS.search(block)
        if not m:
            continue
        start = _ts_to_sec(*m.groups()[:4])
        end = _ts_to_sec(*m.groups()[4:])
        body = block[m.end():].strip()
        body = re.sub(r"<br\s*/?>", " ", body, flags=re.I)
        body = " ".join(body.split())
        entries.append((start, end, body))
    return entries


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ko", required=True, help="original Korean SRT (timing source)")
    ap.add_argument("--zh", required=True, help="translated SRT (text source)")
    ap.add_argument("--video-id", required=True)
    ap.add_argument("--out", required=True, help="output .user.js path")
    ap.add_argument("--title", default=None)
    args = ap.parse_args()

    with open(args.ko, encoding="utf-8-sig") as f:
        ko = parse_srt(f.read())
    with open(args.zh, encoding="utf-8-sig") as f:
        zh = parse_srt(f.read())
    if not ko:
        sys.exit(f"韓文 SRT 解析不到任何段落：{args.ko}")
    if len(zh) != len(ko):
        diff = len(zh) - len(ko)
        sys.exit(
            f"段數不符，已停下未產生腳本：翻譯 SRT {len(zh)} 段，"
            f"原韓文 SRT {len(ko)} 段，{'多' if diff > 0 else '少'} "
            f"{abs(diff)} 段。常見原因：翻譯時合併/拆分了段落，或漏翻。"
            "請要求翻譯保留序號與段數後重跑。")

    drift = max((abs(z[0] - k[0]) for z, k in zip(zh, ko)), default=0.0)
    segments = [Segment(start=k[0], end=k[1], text=k[2]) for k in ko]
    texts = [z[2] for z in zh]
    write_userscript(segments, texts, args.video_id,
                     args.title or args.video_id, args.out, allow_blank=True)
    zh_srt = os.path.splitext(args.out)[0] + ".srt"
    write_srt(segments, zh_srt, texts)
    print(f"完成：{args.out} / {zh_srt}（{len(segments)} 段，"
          f"時間軸用韓文版；翻譯檔時間戳最大偏差 {drift:.2f}s，已忽略）")


if __name__ == "__main__":
    main()
