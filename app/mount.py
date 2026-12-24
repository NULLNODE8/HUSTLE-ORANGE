"""Mount translated subtitles back onto the YouTube player.

Generates a Tampermonkey userscript with the segments embedded. It hooks
the page's <video>, reads currentTime, and shows the Chinese line in an
overlay positioned above the burned-in Korean line. No server, no upload;
seek/pause stay in sync because time comes from the player itself.
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import Segment  # noqa: E402
from i18n import t  # noqa: E402

TEMPLATE = r"""// ==UserScript==
// @name         subtitle-ocr mount (__TITLE__)
// @namespace    subtitle-ocr
// @version      1.0
// @description  Overlay translated subtitles synced to YouTube playback
// @match        https://www.youtube.com/watch*
// @match        https://youtu.be/*
// @grant        none
__UPDATE_LINES__// ==/UserScript==
// 發布給別人時：在上方 metadata 區加兩行（把網址換成你放 .user.js 的位置），
// Tampermonkey 就會自動檢查更新：
//   // @updateURL    https://你的網站/檔名.user.js
//   // @downloadURL  https://你的網站/檔名.user.js
// 產生時傳 update_url=... 給 write_userscript 會自動填好。
(function () {
  'use strict';
  const VIDEO_ID = '__VIDEO_ID__';
  const SEGMENTS = __SEGMENTS__;
  if (!location.href.includes(VIDEO_ID)) return;

  const box = document.createElement('div');
  box.style.cssText = [
    'position:absolute', 'left:50%', 'transform:translateX(-50%)',
    'bottom:15.5%', 'max-width:88%', 'text-align:center', 'z-index:9999',
    'pointer-events:none', 'font-family:"Microsoft JhengHei","PingFang TC",sans-serif',
    'font-weight:700', 'color:#fff', 'line-height:1.35',
    'text-shadow:2px 0 0 #000,-2px 0 0 #000,0 2px 0 #000,0 -2px 0 #000,1px 1px 0 #000,-1px -1px 0 #000',
  ].join(';');
  const inner = document.createElement('span');
  inner.style.cssText = 'background:rgba(0,0,0,.45);border-radius:6px;padding:2px 10px;box-decoration-break:clone;-webkit-box-decoration-break:clone';
  box.appendChild(inner);

  function attach() {
    const player = document.querySelector('#movie_player') || document.querySelector('.html5-video-player');
    const video = document.querySelector('video');
    if (!player || !video) return false;
    if (box.parentElement !== player) player.appendChild(box);
    const fit = () => { box.style.fontSize = Math.max(14, player.clientHeight * 0.045) + 'px'; };
    fit();
    new ResizeObserver(fit).observe(player);
    let last = '';
    const tick = () => {
      if (box.parentElement !== player) player.appendChild(box);
      const t = video.currentTime;
      const seg = SEGMENTS.find(s => t >= s.start && t < s.end);
      const text = seg ? seg.text : '';
      if (text !== last) { last = text; inner.textContent = text; box.style.display = text ? '' : 'none'; }
      requestAnimationFrame(tick);
    };
    tick();
    return true;
  }
  const timer = setInterval(() => { if (attach()) clearInterval(timer); }, 500);
})();
"""


class AlignmentError(ValueError):
    pass


def _hangul_count(text: str) -> int:
    return sum(1 for c in text if "가" <= c <= "힣")


def validate_alignment(segments: list[Segment], texts: list[str],
                       allow_blank: bool = False,
                       lang: str = "zh") -> None:
    """Guard against the one-blank-line shift bug: an extra blank line at
    the head of the translation file shifted every line one segment late
    while the total count still matched. Checks:
    1. line count == segment count (report the difference)
    2. no blank translation for a segment with real Korean text
       (>=6 Hangul chars), unless allow_blank
    3. no translation attached to a noise segment (0 Hangul) while real
       segments are blank -- the signature of a shifted file
    """
    if len(texts) != len(segments):
        diff = len(texts) - len(segments)
        hint = (t(lang, "align_more", n=diff) if diff > 0
                else t(lang, "align_less", n=-diff))
        raise AlignmentError(t(lang, "align_count", texts=len(texts),
                               segments=len(segments), hint=hint))
    blank_real = [i for i, (s, t) in enumerate(zip(segments, texts))
                  if not t.strip() and _hangul_count(s.text) >= 6]
    filled_noise = [i for i, (s, t) in enumerate(zip(segments, texts))
                    if t.strip() and _hangul_count(s.text) == 0]
    if blank_real and filled_noise:
        raise AlignmentError(t(lang, "align_shifted",
                               blank=blank_real[:10],
                               noise=filled_noise[:10]))
    if blank_real and not allow_blank:
        raise AlignmentError(t(lang, "align_blank",
                               blank=blank_real[:10], n=len(blank_real)))


def write_userscript(segments: list[Segment], texts: list[str],
                     video_id: str, title: str, path: str,
                     shift: float = -0.5, update_url: str | None = None,
                     allow_blank: bool = False):
    validate_alignment(segments, texts, allow_blank=allow_blank)
    # shift: segment start is the first sample that read the new line,
    # up to one sample interval (0.5s at 2fps) after the actual change.
    data = [{"start": round(max(0.0, s.start + shift), 2),
             "end": round(max(0.0, s.end + shift), 2), "text": t}
            for s, t in zip(segments, texts) if t.strip()]
    update_lines = (f"// @updateURL    {update_url}\n"
                    f"// @downloadURL  {update_url}\n") if update_url else ""
    script = (TEMPLATE.replace("__TITLE__", title)
              .replace("__VIDEO_ID__", video_id)
              .replace("__UPDATE_LINES__", update_lines)
              .replace("__SEGMENTS__", json.dumps(data, ensure_ascii=False)))
    with open(path, "w", encoding="utf-8") as f:
        f.write(script)
