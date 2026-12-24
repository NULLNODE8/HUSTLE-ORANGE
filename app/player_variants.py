"""趕橘 Hustle Orange — 排版三變體播放頁（三種風格變體）。

攤開風格讓使用者選。三個變體共用同一套同步 JS（影片下方固定高字幕條，定案不疊加、
字幕稿點句跳轉、當前句高亮），只換排版層，判決後勝出者再併回主產生器。

- A 賽事 HUD：風格 類 7 賽事轉播與高密度 HUD（lower-third 控制條、
  等寬數字時間欄、主橘面積壓在約一成內當隊色用）。
- B 編輯直式：風格 類 9 編輯欄目與中文直式＋類 17 中文排版
  （米白紙底、直式品牌錨點一處、正文行長收窄、強調色只點少數處）。
- C 非對稱出血：風格 類 36 非對稱排版 A1 偏軸主標＋A4 破欄出血
  ＋A5 遠端小配重（icon 當配重），手機一欄、出血吃頁邊。

共通約束：主題色 icon 主橘 #E89341、字幕峰值唯一（強度 3）、介面退後、
手機一欄、無左線、無漸層文字、blur 0、字體 ≤2 家族、按鈕 ≥44px。


用法同 player_v2.py，多一個 --variant a|b|c：

    python app/player_variants.py --variant a --ko-srt work/example.ko.srt \
        --zh-srt work/example.zh.srt --video-id VIDEO_ID \
        --title "範例影片" --out work/a-hud.html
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
from player_v2 import _icon_data_uri  # noqa: E402

# 共通骨架：stage/字幕疊加/控制/字幕稿/交代，JS 三版共用
SCRIPT = r"""
<script>
'use strict';
const VIDEO_ID = '__VIDEO_ID__';
const SEGMENTS = __SEGMENTS__;
const stage = document.getElementById('stage');
const sub = document.getElementById('sub');
const subText = document.getElementById('subText');
let enabled = true;
let scale = 1;
let fakeTime = null;
function fit() {
  const base = Math.min(28, Math.max(16, stage.clientWidth * 0.024));
  sub.style.fontSize = (base * scale) + 'px';
}
new ResizeObserver(fit).observe(stage);
fit();
function subtitleAt(t) {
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
    subText.textContent = text; // fixed-height bar stays put when empty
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
const list = document.getElementById('transcript');
const items = SEGMENTS.map((s, i) => {
  const li = document.createElement('li');
  const m = Math.floor(s.start / 60), sec = Math.floor(s.start % 60);
  li.innerHTML = '<time>' + m + ':' + String(sec).padStart(2, '0') + '</time>';
  li.appendChild(document.createTextNode(s.text));
  li.addEventListener('click', () => {
    if (player && player.seekTo) { player.seekTo(s.start, true); player.playVideo(); }
    fakeTime = s.start;
  });
  list.appendChild(li);
  return li;
});
let nowIdx = -1;
setInterval(() => {
  let t = fakeTime;
  if (t === null && player && player.getCurrentTime) {
    try { t = player.getCurrentTime(); } catch (e) { t = null; }
  }
  if (t === null) return;
  const idx = SEGMENTS.findIndex(s => t >= s.start && t < s.end);
  if (idx !== nowIdx) {
    if (items[nowIdx]) items[nowIdx].classList.remove('now');
    nowIdx = idx;
    if (items[nowIdx]) items[nowIdx].classList.add('now');
  }
}, 250);
const toggle = document.getElementById('toggle');
toggle.addEventListener('click', () => {
  enabled = !enabled;
  toggle.textContent = '中文字幕：' + (enabled ? '開' : '關');
  toggle.setAttribute('aria-pressed', String(enabled));
});
document.getElementById('smaller').addEventListener('click', () => { scale = Math.max(0.6, scale - 0.15); fit(); });
document.getElementById('bigger').addEventListener('click', () => { scale = Math.min(1.8, scale + 0.15); fit(); });
if (params.has('measure')) {
  setTimeout(() => {
    const r = document.getElementById('sub').getBoundingClientRect();
    const st = stage.getBoundingClientRect();
    document.title = 'MEASURE scrollW=' + document.documentElement.scrollWidth +
      ' innerW=' + window.innerWidth +
      ' subTop=' + Math.round(r.top) + ' stageBottom=' + Math.round(st.bottom) +
      ' subH=' + Math.round(r.height) +
      ' subText=' + document.getElementById('subText').textContent;
  }, 600);
}
</script>
"""

COMMON_CSS = r"""
  * { box-sizing: border-box; }
  .stage { position:relative; width:100%; aspect-ratio:16/9; background:#000; }
  .stage iframe, .stage #yt { position:absolute; inset:0; width:100%; height:100%; border:0; }
  .subtitle-bar { height:108px; display:flex; align-items:center; justify-content:center;
         text-align:center; background:#17100c; color:#fff; font-weight:700;
         line-height:1.4; white-space:pre-line; padding:10px 18px; overflow:hidden; }
  .subtitle-bar span { max-width:92%; transition:opacity 160ms linear; }
  @media (prefers-reduced-motion: reduce) { .subtitle-bar span { transition:none; } }
  @media (max-width:640px) { .subtitle-bar { height:92px; padding:8px 12px; } }
  button { font:inherit; min-height:44px; cursor:pointer; }
  .transcript { margin:0; padding:0; list-style:none; }
  .transcript li { min-height:44px; cursor:pointer; }
  .transcript time { font-variant-numeric:tabular-nums; }
"""

# A：類 7 賽事 HUD —— 深色劇場、lower-third 控制條貼舞台下緣、等寬時間欄
CSS_A = r"""
  body { margin:0; background:#14100c; color:#f3e9e2;
         font-family:"Microsoft JhengHei","PingFang TC",sans-serif; }
  main { max-width:1100px; margin:0 auto; padding:14px 16px 32px; }
  .topbar { display:flex; align-items:center; gap:10px; padding-bottom:10px;
            border-bottom:2px solid #E89341; }
  .topbar img { width:34px; height:34px; border-radius:8px; }
  .topbar .brand { font-weight:700; letter-spacing:.06em; font-size:15px; }
  .topbar .meta { margin-left:auto; color:#c9a68f; font-size:13px;
                  font-variant-numeric:tabular-nums; }
  h1 { font-size:19px; line-height:1.4; margin:14px 0 4px; font-weight:700; }
  .fact { color:#c9a68f; font-size:14px; margin:0 0 12px; }
  .fact a { color:#E89341; }
  .stage { outline:1px solid #3a2a1e; outline-offset:-1px; }
  .lowerthird { display:flex; flex-wrap:wrap; gap:8px; align-items:center;
                background:#1e150f; padding:10px 12px; }
  .lowerthird .bug { background:#E89341; color:#2a1a12; font-weight:700;
                     font-size:14px; padding:6px 10px; border-radius:4px;
                     font-variant-numeric:tabular-nums; }
  .lowerthird button { font-size:15px; padding:8px 14px; border-radius:4px;
                       border:1px solid #57402c; background:#14100c; color:#f3e9e2; }
  .lowerthird button[aria-pressed="true"] { background:#E89341; color:#2a1a12; border-color:#E89341; }
  .hint { color:#a98a72; font-size:14px; line-height:1.6; margin:12px 0 0; }
  .transcript { margin-top:16px; }
  .transcript li { display:flex; gap:12px; align-items:baseline;
                   padding:10px 12px; font-size:15px; line-height:1.5;
                   border-bottom:1px solid #2a1e15; }
  .transcript li:hover { background:#1e150f; }
  .transcript time { color:#c9a68f; font-size:13px; min-width:44px; }
  .transcript li.now { background:rgba(232,147,65,.16); font-weight:700; }
  .transcript li.now time { background:#E89341; color:#2a1a12; font-weight:700;
                            border-radius:4px; padding:1px 6px; }
  details { margin-top:18px; color:#c9a68f; font-size:14px; line-height:1.7; }
  summary { cursor:pointer; color:#E89341; min-height:44px; }
  .vnote { color:#7d6552; font-size:13px; margin-top:24px; }
  @media (max-width:640px) { main { padding:10px 10px 28px; } h1 { font-size:17px; } }
"""

# B：類 9 編輯欄目＋類 17 中文排版 —— 米白紙底、直式錨點一處、窄欄
CSS_B = r"""
  body { margin:0; background:#FFF4E2; color:#2a1a12;
         font-family:"Microsoft JhengHei","PingFang TC",sans-serif; }
  main { max-width:780px; margin:0 auto; padding:28px 24px 40px; }
  .masthead { display:flex; justify-content:space-between; align-items:flex-start; gap:16px; }
  .masthead .brandrow { display:flex; align-items:center; gap:10px; }
  .masthead img { width:40px; height:40px; border-radius:10px; }
  .masthead .brand { font-family:"Noto Serif TC","Songti TC",serif;
                     font-weight:700; font-size:17px; letter-spacing:.08em; }
  .spine { writing-mode:vertical-rl; letter-spacing:.3em; font-size:15px;
           font-family:"Noto Serif TC","Songti TC",serif; font-weight:700;
           color:#2a1a12; padding-top:2px; }
  .spine b { color:#C96F22; font-weight:700; }
  h1 { font-family:"Noto Serif TC","Songti TC",serif; font-size:27px;
       line-height:1.45; letter-spacing:.04em; margin:22px 0 8px; font-weight:700; }
  .fact { color:#7a5a40; font-size:14px; line-height:1.7; margin:0 0 18px; }
  .fact a { color:#C96F22; }
  .stage { outline:2px solid #2a1a12; outline-offset:-2px; }
  .bar { display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin-top:14px; }
  .bar button { font-size:15px; padding:8px 16px; border-radius:999px;
                border:1px solid #2a1a12; background:transparent; color:#2a1a12; }
  .bar button[aria-pressed="true"] { background:#E89341; border-color:#E89341; font-weight:700; }
  .hint { color:#7a5a40; font-size:14px; line-height:1.8; margin:14px 0 0; }
  .transcript { margin-top:22px; }
  .transcript li { display:flex; gap:14px; align-items:baseline;
                   padding:10px 6px; font-size:15px; line-height:1.75;
                   border-bottom:1px solid #ecd9bd; }
  .transcript li:hover { background:#ffecd2; }
  .transcript time { color:#a4764f; font-size:13px; min-width:44px; }
  .transcript li.now { background:#E89341; font-weight:700; border-radius:6px; }
  .transcript li.now time { color:#2a1a12; }
  details { margin-top:20px; color:#7a5a40; font-size:14px; line-height:1.8; }
  summary { cursor:pointer; color:#C96F22; min-height:44px; font-weight:700; }
  .vnote { color:#b08c66; font-size:13px; margin-top:28px; }
  @media (max-width:640px) {
    main { padding:18px 16px 32px; }
    h1 { font-size:22px; }
    .spine { font-size:14px; }
  }
"""

# C：類 36 非對稱 A1 偏軸＋A4 出血＋A5 配重 —— 舞台滿版出血、標題 62% 欄
CSS_C = r"""
  body { margin:0; background:#FFF4E2; color:#2a1a12; overflow-x:hidden;
         font-family:"Microsoft JhengHei","PingFang TC",sans-serif; }
  .head { max-width:1100px; margin:0 auto; padding:26px 16px 0; position:relative; }
  .brandrow { display:flex; align-items:center; gap:10px; font-weight:700;
              letter-spacing:.06em; font-size:15px; }
  .brandrow img { width:36px; height:36px; border-radius:8px; }
  h1 { width:62%; font-size:30px; line-height:1.35; letter-spacing:.02em;
       margin:20px 0 10px; font-weight:800; }
  .fact { width:62%; color:#7a5a40; font-size:14px; line-height:1.7; margin:0 0 20px; }
  .fact a { color:#C96F22; }
  .counterweight { position:absolute; right:16px; bottom:6px; width:76px; height:76px;
                   border-radius:16px; }
  .bleed { width:100vw; margin-left:calc(50% - 50vw); }
  .stage { outline:2px solid #E89341; outline-offset:-2px; }
  .below { max-width:1100px; margin:0 auto; padding:0 16px 40px; }
  .bar { display:flex; flex-wrap:wrap; gap:8px; align-items:center;
         margin:16px 0 0 12%; }
  .bar button { font-size:15px; padding:8px 16px; border-radius:8px;
                border:2px solid #2a1a12; background:#FFF4E2; color:#2a1a12; font-weight:700; }
  .bar button[aria-pressed="true"] { background:#E89341; border-color:#E89341; }
  .hint { margin:14px 0 0 12%; color:#7a5a40; font-size:14px; line-height:1.7; }
  .transcript { margin:22px 0 0 12%; }
  .transcript li { display:flex; gap:14px; align-items:baseline;
                   padding:10px 12px; font-size:15px; line-height:1.6;
                   border-bottom:1px solid #ecd9bd; }
  .transcript li:hover { background:#ffecd2; }
  .transcript time { color:#a4764f; font-size:13px; min-width:44px; }
  .transcript li.now { background:#E89341; font-weight:700; border-radius:6px; }
  .transcript li.now time { color:#2a1a12; }
  details { margin:20px 0 0 12%; color:#7a5a40; font-size:14px; line-height:1.8; }
  summary { cursor:pointer; color:#C96F22; min-height:44px; font-weight:700; }
  .vnote { margin:28px 0 0 12%; color:#b08c66; font-size:13px; }
  @media (max-width:640px) {
    .head { padding:18px 16px 0; }
    h1 { width:86%; font-size:23px; }
    .fact { width:70%; }
    .counterweight { width:60px; height:60px; right:12px; }
    .bar, .hint, .transcript, details, .vnote { margin-left:0; }
  }
"""

BODY_A = r"""
<main>
  <div class="topbar">
    <img src="__ICON__" alt="趕橘 Hustle Orange icon">
    <span class="brand">趕橘 Hustle Orange</span>
    <span class="meta">__SEG_COUNT__ 段 · 中文字幕</span>
  </div>
  <h1>__TITLE__</h1>
  <p class="fact">零安裝，開頁按播放就看，中文顯示在影片下方字幕條。
  <a href="https://youtu.be/__VIDEO_ID__" target="_blank" rel="noopener">原片在 YouTube</a></p>
  <div class="stage" id="stage">
    <div id="yt"></div>
  </div>
  <div class="subtitle-bar" id="sub" aria-live="polite"><span id="subText"></span></div>
  <div class="lowerthird">
    <span class="bug">__SEG_COUNT__ 段</span>
    <button id="toggle" aria-pressed="true">中文字幕：開</button>
    <button id="smaller">字小一點</button>
    <button id="bigger">字大一點</button>
  </div>
  <p class="hint">跟著播放自動同步，暫停、拖進度都會跟。建議關掉 YouTube 自動 CC，
  免得和中文打架。點下面任一句可跳到那一段。</p>
  <ol class="transcript" id="transcript" aria-label="字幕稿"></ol>
  <details>
    <summary>字幕怎麼來的</summary>
    <p>韓文燒錄字幕由本機 OCR 讀取、合併時間段後整批翻譯，選手名與英雄名照詞彙庫。
    不是官方字幕，少數句子可能有誤讀；時間軸精度約 0.5 秒。</p>
  </details>
  <p class="vnote">風格 變體 A：類 7 賽事 HUD。判決用，定案後併回主產生器。</p>
</main>
"""

BODY_B = r"""
<main>
  <div class="masthead">
    <div class="brandrow">
      <img src="__ICON__" alt="趕橘 Hustle Orange icon">
      <span class="brand">趕橘 Hustle Orange</span>
    </div>
    <div class="spine" aria-hidden="true">趕在字幕<b>之前</b></div>
  </div>
  <h1>__TITLE__</h1>
  <p class="fact">__SEG_COUNT__ 段中文字幕，零安裝，開頁按播放就看，中文顯示在影片下方字幕條。
  <a href="https://youtu.be/__VIDEO_ID__" target="_blank" rel="noopener">原片在 YouTube</a></p>
  <div class="stage" id="stage">
    <div id="yt"></div>
  </div>
  <div class="subtitle-bar" id="sub" aria-live="polite"><span id="subText"></span></div>
  <div class="bar">
    <button id="toggle" aria-pressed="true">中文字幕：開</button>
    <button id="smaller">字小一點</button>
    <button id="bigger">字大一點</button>
  </div>
  <p class="hint">跟著播放自動同步，暫停、拖進度都會跟。建議關掉 YouTube 自動 CC，
  免得和中文打架。點下面任一句可跳到那一段。</p>
  <ol class="transcript" id="transcript" aria-label="字幕稿"></ol>
  <details>
    <summary>字幕怎麼來的</summary>
    <p>韓文燒錄字幕由本機 OCR 讀取、合併時間段後整批翻譯，選手名與英雄名照詞彙庫。
    不是官方字幕，少數句子可能有誤讀；時間軸精度約 0.5 秒。</p>
  </details>
  <p class="vnote">風格 變體 B：類 9 編輯欄目＋類 17 中文排版。判決用，定案後併回主產生器。</p>
</main>
"""

BODY_C = r"""
<div class="head">
  <div class="brandrow">
    <img src="__ICON__" alt="趕橘 Hustle Orange icon">
    <span>趕橘 Hustle Orange</span>
  </div>
  <h1>__TITLE__</h1>
  <p class="fact">__SEG_COUNT__ 段中文字幕，零安裝，開頁按播放就看，中文顯示在影片下方字幕條。
  <a href="https://youtu.be/__VIDEO_ID__" target="_blank" rel="noopener">原片在 YouTube</a></p>
  <img class="counterweight" src="__ICON__" alt="" aria-hidden="true">
</div>
<div class="bleed">
  <div class="stage" id="stage">
    <div id="yt"></div>
  </div>
  <div class="subtitle-bar" id="sub" aria-live="polite"><span id="subText"></span></div>
</div>
<div class="below">
  <div class="bar">
    <button id="toggle" aria-pressed="true">中文字幕：開</button>
    <button id="smaller">字小一點</button>
    <button id="bigger">字大一點</button>
  </div>
  <p class="hint">跟著播放自動同步，暫停、拖進度都會跟。建議關掉 YouTube 自動 CC，
  免得和中文打架。點下面任一句可跳到那一段。</p>
  <ol class="transcript" id="transcript" aria-label="字幕稿"></ol>
  <details>
    <summary>字幕怎麼來的</summary>
    <p>韓文燒錄字幕由本機 OCR 讀取、合併時間段後整批翻譯，選手名與英雄名照詞彙庫。
    不是官方字幕，少數句子可能有誤讀；時間軸精度約 0.5 秒。</p>
  </details>
  <p class="vnote">風格 變體 C：類 36 非對稱（A1 偏軸＋A4 出血＋A5 配重）。判決用，定案後併回主產生器。</p>
</div>
"""

VARIANTS = {
    "a": (CSS_A, BODY_A, "A 賽事 HUD"),
    "b": (CSS_B, BODY_B, "B 編輯直式"),
    "c": (CSS_C, BODY_C, "C 非對稱出血"),
}


def write_variant(variant: str, segments: list[Segment], texts: list[str],
                  video_id: str, title: str, path: str,
                  shift: float = -0.5, allow_blank: bool = False,
                  check: str = "full"):
    if variant not in VARIANTS:
        raise ValueError(f"variant 要 a/b/c，收到 {variant!r}")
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
    css, body, label = VARIANTS[variant]
    page = f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}｜趕橘 Hustle Orange 中文字幕播放頁（風格 {label}）</title>
<link rel="icon" href="__ICON__">
<style>{COMMON_CSS}{css}</style>
</head>
<body>
{body}
{SCRIPT}
</body>
</html>
"""
    page = (page.replace("__TITLE__", html.escape(title))
            .replace("__ICON__", _icon_data_uri())
            .replace("__VIDEO_ID__", video_id)
            .replace("__SEG_COUNT__", str(len(data)))
            .replace("__SEGMENTS__",
                     json.dumps(data, ensure_ascii=False).replace("</", "<\\/")))
    with open(path, "w", encoding="utf-8") as f:
        f.write(page)
    return len(data)


def _main() -> int:
    ap = argparse.ArgumentParser(
        description="趕橘 Hustle Orange：風格 三變體播放頁（a 賽事HUD / b 編輯直式 / c 非對稱出血）")
    ap.add_argument("--variant", choices=["a", "b", "c"], required=True)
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
        check = "count"
    elif args.segments and args.texts:
        check = "full"
        from pipeline import load_segments
        segments = load_segments(args.segments)
        with open(args.texts, encoding="utf-8") as f:
            texts = f.read().split("\n")
    else:
        ap.error("要嘛 --segments+--texts，要嘛 --ko-srt+--zh-srt")
    n = write_variant(args.variant, segments, texts, args.video_id,
                      args.title or args.video_id, args.out,
                      allow_blank=args.allow_blank, check=check)
    print(json.dumps({"ok": True, "variant": args.variant,
                      "out": args.out, "segments": n}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
