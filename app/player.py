"""Self-hosted player page: YouTube IFrame embed + translated overlay.

Alternative to the Tampermonkey mount for viewers who install nothing:
one standalone HTML file embeds the YouTube player (IFrame API) and
shows the translated line above the burned-in Korean line, synced by
player.getCurrentTime() so pause/seek follow automatically.

CLI integration (planned, not wired yet): the main CLI can import
write_player() behind `mount --player` or a `player` subcommand:

    python app/cli.py mount --segments work/out.segments.json \
        --texts work/out.zh.txt --video-id <ID> --player \
        --out work/out-player.html

Until then this module runs standalone:

    python app/player.py --segments work/example.segments.json \
        --texts work/example.zh.txt --video-id VIDEO_ID \
        --title "範例影片" --out work/example-player.html
"""
from __future__ import annotations

import argparse
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import Segment  # noqa: E402
from mount import validate_alignment  # noqa: E402

TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__｜中文字幕播放頁</title>
<style>
  * { box-sizing: border-box; }
  body { margin:0; background:#1a120d; color:#f3e9e2;
         font-family:"Microsoft JhengHei","PingFang TC",sans-serif; }
  main { max-width:1100px; margin:0 auto; padding:16px; }
  h1 { color:#E0784A; font-size:20px; line-height:1.4; margin:4px 0 12px; font-weight:700; }
  .stage { position:relative; width:100%; aspect-ratio:16/9; background:#000;
           outline:2px solid #C7501F; outline-offset:-2px; }
  .stage iframe, .stage #yt { position:absolute; inset:0; width:100%; height:100%; border:0; }
  .sub { position:absolute; left:50%; transform:translateX(-50%); bottom:15.5%;
         max-width:88%; text-align:center; z-index:10; pointer-events:none;
         font-weight:700; color:#fff; line-height:1.35; white-space:pre-line;
         text-shadow:2px 0 0 #000,-2px 0 0 #000,0 2px 0 #000,0 -2px 0 #000,
                     1px 1px 0 #000,-1px -1px 0 #000; }
  .sub span { background:rgba(0,0,0,.45); border-radius:6px; padding:2px 10px;
              box-decoration-break:clone; -webkit-box-decoration-break:clone; }
  .bar { display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin-top:12px; }
  .bar button { font:inherit; font-size:15px; padding:8px 14px; border-radius:8px;
                border:1px solid #C7501F; background:#2a1a12; color:#f3e9e2; cursor:pointer; }
  .bar button[aria-pressed="true"] { background:#C7501F; color:#fff; }
  .hint { color:#c9a68f; font-size:14px; line-height:1.6; margin-top:10px; }
  @media (max-width:640px) { main { padding:10px; } h1 { font-size:17px; } }
</style>
</head>
<body>
<main>
  <h1>__TITLE__</h1>
  <div class="stage" id="stage">
    <div id="yt"></div>
    <div class="sub" id="sub" style="display:none"><span id="subText"></span></div>
  </div>
  <div class="bar">
    <button id="toggle" aria-pressed="true">中文字幕：開</button>
    <button id="smaller">字小一點</button>
    <button id="bigger">字大一點</button>
  </div>
  <p class="hint">中文疊在燒錄韓文字幕上方，跟著播放自動同步，暫停、拖進度都會跟。
  建議關掉 YouTube 自動 CC，免得和中文打架。</p>
</main>
<script>
'use strict';
const VIDEO_ID = '__VIDEO_ID__';
const SEGMENTS = __SEGMENTS__;
const stage = document.getElementById('stage');
const sub = document.getElementById('sub');
const subText = document.getElementById('subText');
let enabled = true;
let scale = 1;
let fakeTime = null; // headless test hook: __setFakeTime(seconds|null)

function fit() {
  sub.style.fontSize = Math.max(14, stage.clientHeight * 0.045 * scale) + 'px';
}
new ResizeObserver(fit).observe(stage);
fit();

function subtitleAt(t) {
  // caption [說明] line above dialogue when both are active
  const active = SEGMENTS.filter(s => t >= s.start && t < s.end)
    .sort((a, b) => (a.kind === 'caption' ? 0 : 1) - (b.kind === 'caption' ? 0 : 1));
  return active.map(s => s.text).join('\n');
}
window.__subtitleAt = subtitleAt;
window.__setFakeTime = (t) => { fakeTime = t; };

let player = null;
let last = '';
function tick() {
  let t = fakeTime;
  if (t === null && player && player.getCurrentTime) {
    try { t = player.getCurrentTime(); } catch (e) { t = null; }
  }
  const text = (enabled && t !== null) ? subtitleAt(t) : '';
  if (text !== last) {
    last = text;
    subText.textContent = text;
    sub.style.display = text ? '' : 'none';
  }
  requestAnimationFrame(tick);
}
requestAnimationFrame(tick);

const params = new URLSearchParams(location.search);
const startAt = parseFloat(params.get('t')) || 0;
if (params.has('fake')) fakeTime = parseFloat(params.get('fake')) || 0;
window.onYouTubeIframeAPIReady = function () {
  player = new YT.Player('yt', {
    videoId: VIDEO_ID,
    playerVars: { rel: 0, playsinline: 1, cc_load_policy: 0, start: Math.floor(startAt) },
    events: { onReady: (e) => { if (startAt) e.target.seekTo(startAt, true); } },
  });
};
const tag = document.createElement('script');
tag.src = 'https://www.youtube.com/iframe_api';
document.head.appendChild(tag);

const toggle = document.getElementById('toggle');
toggle.addEventListener('click', () => {
  enabled = !enabled;
  toggle.textContent = '中文字幕：' + (enabled ? '開' : '關');
  toggle.setAttribute('aria-pressed', String(enabled));
});
document.getElementById('smaller').addEventListener('click', () => { scale = Math.max(0.6, scale - 0.15); fit(); });
document.getElementById('bigger').addEventListener('click', () => { scale = Math.min(1.8, scale + 0.15); fit(); });
</script>
</body>
</html>
"""


def write_player(segments: list[Segment], texts: list[str],
                 video_id: str, title: str, path: str,
                 shift: float = -0.5, allow_blank: bool = False,
                 check: str = "full"):
    """Write the standalone player page. Same alignment guard and
    -0.5s sampling shift as the Tampermonkey mount. check="count"
    only verifies segment count (SRT mode, where timing comes from
    the Korean SRT and blank fragments are legitimate)."""
    if check == "count":
        if len(texts) != len(segments):
            raise ValueError(
                f"段數不符：譯文 {len(texts)} 段，段落 {len(segments)} 段")
    else:
        validate_alignment(segments, texts, allow_blank=allow_blank)
    data = [{"start": round(max(0.0, s.start + shift), 2),
             "end": round(max(0.0, s.end + shift), 2),
             "kind": s.kind, "text": t}
            for s, t in zip(segments, texts) if t.strip()]
    page = (TEMPLATE.replace("__TITLE__", html.escape(title))
            .replace("__VIDEO_ID__", video_id)
            .replace("__SEGMENTS__",
                     json.dumps(data, ensure_ascii=False).replace("</", "<\\/")))
    with open(path, "w", encoding="utf-8") as f:
        f.write(page)
    return len(data)


def _main() -> int:
    ap = argparse.ArgumentParser(description="產生自製播放頁（YouTube 內嵌＋中文疊加）")
    ap.add_argument("--segments", help="segments.json 路徑（配 --texts）")
    ap.add_argument("--texts", help="翻譯檔，一段一行")
    ap.add_argument("--ko-srt", help="韓文 SRT（時間軸來源，配 --zh-srt）")
    ap.add_argument("--zh-srt", help="翻譯 SRT（文字來源）")
    ap.add_argument("--video-id", required=True)
    ap.add_argument("--title", default="")
    ap.add_argument("--out", required=True)
    ap.add_argument("--allow-blank", action="store_true")
    args = ap.parse_args()

    if args.ko_srt and args.zh_srt:
        from from_srt import parse_srt
        with open(args.ko_srt, encoding="utf-8-sig") as f:
            ko = parse_srt(f.read())
        with open(args.zh_srt, encoding="utf-8-sig") as f:
            zh = parse_srt(f.read())
        if len(zh) != len(ko):
            ap.error(f"段數不符：翻譯 SRT {len(zh)} 段，原韓文 SRT {len(ko)} 段")
        segments = [Segment(start=k[0], end=k[1], text=k[2]) for k in ko]
        texts = [z[2] for z in zh]
        args.allow_blank = True
        check = "count"
    elif args.segments and args.texts:
        check = "full"
        from pipeline import load_segments
        segments = load_segments(args.segments)
        with open(args.texts, encoding="utf-8") as f:
            # one line per segment, trailing blank lines are real (empty
            # translations); validate_alignment catches count mismatches
            texts = f.read().split("\n")
    else:
        ap.error("要嘛 --segments+--texts，要嘛 --ko-srt+--zh-srt")
    n = write_player(segments, texts, args.video_id,
                     args.title or args.video_id, args.out,
                     allow_blank=args.allow_blank, check=check)
    print(json.dumps({"ok": True, "out": args.out, "segments": n},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
