"""One-click: YouTube link -> Tampermonkey subtitle script.

Default is fully automatic with the Korean OCR text itself (no waiting for
translation): download 480p/30fps video-only -> OCR segments -> Korean
.user.js + Korean SRT. If a translation file <outdir>/<video-id>.zh.txt
already exists (one line per segment, blank lines kept), a Chinese
.user.js + SRT + ASS are produced as well, after alignment validation.
Without it, a <video-id>.todo.txt lists the lines awaiting translation;
nothing pretends the translation step is automatic.

Usage (prefer the unified CLI; this file stays as library/back-compat):
  python app/cli.py oneclick https://youtu.be/VIDEO_ID --json
"""
from __future__ import annotations

import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import write_ass, write_srt  # noqa: E402
from download import download  # noqa: E402
from mount import AlignmentError, validate_alignment, write_userscript  # noqa: E402
from pipeline import run, save_segments  # noqa: E402


def video_id_from_url(url: str) -> str:
    m = re.search(r"(?:youtu\.be/|youtube\.com/(?:watch\?v=|shorts/|live/))"
                  r"([A-Za-z0-9_-]{6,})", url)
    if not m:
        raise ValueError(f"看不出 YouTube 影片 ID：{url}")
    return m.group(1)


INSTALL_STEPS = """
安裝到 Tampermonkey：
1. Chrome 先確認 Tampermonkey 已安裝，且 chrome://extensions 裡
   Tampermonkey 詳細資料的「允許使用者指令碼」有打開。
2. 把 .user.js 檔拖進 Chrome 視窗，Tampermonkey 會跳安裝頁，按「安裝」。
   （或開 Tampermonkey 控制台 → 新增腳本 → 貼上檔案內容 → Cmd/Ctrl+S）
3. 回 YouTube 影片頁重新整理，按播放，字幕會疊在燒錄字幕上方。
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--outdir", default="work/oneclick")
    ap.add_argument("--height", type=int, default=480)
    ap.add_argument("--workers", type=int, default=None)
    ap.add_argument("--video", default=None,
                    help="use this local video file instead of downloading")
    ap.add_argument("--duration", type=float, default=None,
                    help="only process the first N seconds (testing)")
    args = ap.parse_args()

    vid = video_id_from_url(args.url)
    os.makedirs(args.outdir, exist_ok=True)
    prefix = os.path.join(args.outdir, vid)

    video = args.video
    if not video:
        video = download(args.url, prefix + ".mp4", height=args.height)
        print(f"downloaded: {video} ({os.path.getsize(video)/1e6:.1f} MB)")

    stats: dict = {}
    segments = run(video, prefix + "-frames", duration=args.duration,
                   workers=args.workers, stats=stats)
    save_segments(segments, prefix + ".segments.json")
    write_srt(segments, prefix + ".ko.srt")
    ko_texts = [s.text for s in segments]
    write_userscript(segments, ko_texts, vid, vid, prefix + ".ko.user.js",
                     allow_blank=True)
    print(f"韓文版完成：{prefix}.ko.user.js / {prefix}.ko.srt"
          f"（{len(segments)} 段，OCR {stats['ocr_calls']}/"
          f"{stats['total_frames']} 幀，跳過 {stats['skip_ratio']:.0%}）")

    zh_path = prefix + ".zh.txt"
    if os.path.exists(zh_path):
        with open(zh_path, encoding="utf-8") as f:
            texts = f.read().splitlines()
        try:
            validate_alignment(segments, texts)
        except AlignmentError as e:
            sys.exit(f"中文翻譯對齊檢查失敗，未產生中文版：{e}")
        write_userscript(segments, texts, vid, vid, prefix + ".zh.user.js")
        write_srt(segments, prefix + ".zh.srt", texts)
        write_ass(segments, prefix + ".zh.ass", texts)
        print(f"中文版完成：{prefix}.zh.user.js / {prefix}.zh.srt / "
              f"{prefix}.zh.ass")
    else:
        todo = prefix + ".todo.txt"
        with open(todo, "w", encoding="utf-8") as f:
            f.write("# 待翻譯：把每段韓文翻成中文，一段一行寫進 "
                    f"{os.path.basename(zh_path)}（空行要保留），"
                    "再重跑 oneclick 就會產中文版。\n")
            for i, s in enumerate(segments):
                f.write(f"{i}\t{s.start:.1f}-{s.end:.1f}\t{s.text}\n")
        print(f"尚無翻譯檔，待翻清單：{todo}（韓文版已可直接用）")

    print(INSTALL_STEPS)
    print(f"腳本路徑：{os.path.abspath(prefix + '.ko.user.js')}")


if __name__ == "__main__":
    main()
