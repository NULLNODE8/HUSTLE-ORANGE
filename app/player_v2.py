"""趕橘 Hustle Orange — self-hosted player page (B 編輯直式版): YouTube IFrame embed + translated subtitle bar below the video.

Alternative to the Tampermonkey mount for viewers who install nothing:
one standalone HTML file embeds the YouTube player (IFrame API) and
shows the translated line in a fixed-height bar below the stage
(使用者 定案：影片下方就好，不疊加), synced by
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
<title>__TITLE__｜趕橘 Hustle Orange 中文字幕播放頁</title>
<link rel="icon" href="__ICON__">
<style>
  /* === 編輯直式版面 + 動效系統 === */
  :root {
    /* 趕橘 Icon 延伸配色：暖奶油底 / 貼紙白 / 墨炭 / 柑橘 / 葉綠 / 閃星金 */
    --paper: #FDF4E6;
    --paper-soft: #F6E9D5;
    --paper-hover: #FFF9EF;
    --card: #FFFFFF;
    --ink1: #23201E;
    --ink1-muted: #675B51;        /* WCAG AA ≥ 5.9:1 on #FDF4E6 */
    --ink1-rule: rgba(35, 32, 30, 0.18);
    --ink1-rule-soft: rgba(35, 32, 30, 0.10);
    --ink2: #E89341;              /* 柑橘主色（icon 取樣值） */
    --ink2-text: #B85A0E;         /* 文字用深橘，高對比 */
    --ink2-tint: rgba(232, 147, 65, 0.16);
    --leaf: #3D6E4E;              /* 葉綠副色（僅品牌英文） */
    --spark: #F0C65A;             /* 四角閃星金 */
    --stage-bg: #FFFFFF;
    --stage-ink: #23201E;

    /* 貼紙系圓潤圓角 */
    --r-md: 14px;
    --r-lg: 22px;
    --r-pill: 999px;

    /* 圓潤親切字體（呼應貼紙粗圓字） */
    --font-serif: "PingFang TC", "Hiragino Maru Gothic ProN", "Microsoft JhengHei", "Segoe UI", Roboto, "Noto Sans", sans-serif;
    --font-sans: "PingFang TC", "Microsoft JhengHei", "Segoe UI", Roboto, "Noto Sans", sans-serif;

    /* 零過衝曲線（UI 規範） */
    --ease-paper: cubic-bezier(0.22, 1, 0.36, 1);
    --dur-press: 80ms;
    --dur-ui: 180ms;
    --dur-panel: 240ms;
    --dur-enter: 420ms;

    /* 貼紙立體感柔和陰影（零純黑） */
    --shadow-stage: 0 12px 28px -16px rgba(35, 32, 30, 0.14), 0 4px 0 rgba(35, 32, 30, 0.05);
    --shadow-sticker: 0 2px 0 rgba(35, 32, 30, 0.07);
    --shadow-soft: 0 2px 8px -2px rgba(35, 32, 30, 0.06);
  }

  * { box-sizing: border-box; }
  [hidden] { display: none !important; }

  html {
    background: var(--paper);
    color: var(--ink1);
    -webkit-text-size-adjust: 100%;
  }

  body {
    margin: 0;
    min-height: 100svh;
    background: var(--paper);
    color: var(--ink1);
    font-family: var(--font-sans);
    font-size: 15px;
    line-height: 1.75;
    line-break: strict;
    position: relative;
  }

  /* 乾淨淺色底，移除紙紋噪點覆蓋 */

  /* progress-transform：3px 圓頭閱讀進度條，不可捲動時隱藏 */
  .scroll-progress {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    border-radius: 0 var(--r-pill) var(--r-pill) 0;
    background: var(--ink2);
    transform-origin: left center;
    transform: scaleX(0);
    opacity: 0;
    pointer-events: none;
    z-index: 60;
    transition: opacity var(--dur-ui) var(--ease-paper);
  }
  .scroll-progress.visible { opacity: 1; }

  main {
    max-width: 780px;
    margin: 0 auto;
    padding: clamp(24px, 4vw, 40px) clamp(16px, 4vw, 32px) calc(48px + env(safe-area-inset-bottom, 0px));
  }

  /* === 語言切換（zh/en/vi，膠囊分段控制，觸控 ≥44px） === */
  .lang-switch {
    display: flex;
    justify-content: flex-end;
    margin-bottom: 14px;
  }
  .lang-group {
    display: flex;
    gap: 4px;
    background: var(--paper-soft);
    border: 1.5px solid var(--ink1-rule-soft);
    border-radius: var(--r-pill);
    padding: 3px;
    box-shadow: inset 0 1px 2px rgba(35, 32, 30, 0.05);
  }
  .lang-group button {
    min-width: 44px;
    min-height: 44px;
    border-color: transparent;
    background: transparent;
    box-shadow: none;
    padding: 8px 16px;
  }
  .lang-group button[aria-pressed="true"] {
    background: var(--ink2);
    color: #FFFFFF;
    border-color: transparent;
  }
  /* 英/越直式錨點字較長，縮小字級與字距防溢出 */
  html:not([lang="zh-Hant"]) .spine {
    font-size: 12px;
    letter-spacing: 0.16em;
  }

  /* === 類 9 編輯欄目＋類 36 A7 直橫混排錨點 === */
  .masthead {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 20px;
    padding-bottom: 18px;
    position: relative;
  }
  /* enter-title-then-rule：標題落定後髮絲線生長 */
  .masthead::after {
    content: "";
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    height: 1px;
    border-radius: var(--r-pill);
    background: var(--ink1-rule-soft);
    transform-origin: left center;
    animation: ruleGrow 240ms var(--ease-paper) 180ms both;
  }

  .masthead-main {
    min-width: 0;
    flex: 1 1 auto;
  }

  .masthead .brandrow {
    display: flex;
    align-items: center;
    gap: 10px;
  }
  /* silk-hover-sheen (icon版) + 放大彈跳 */
  .brand-icon-wrap {
    position: relative;
    width: 48px;
    height: 48px;
    border-radius: 14px;
    flex-shrink: 0;
    overflow: hidden;
    background: #FFFFFF;
    border: 3px solid #FFFFFF;
    box-shadow: 0 4px 12px -4px rgba(35, 32, 30, 0.16), 0 2px 0 rgba(35, 32, 30, 0.06);
    z-index: 2;
    transform-origin: center center;
    transition: transform 220ms var(--ease-paper), box-shadow 220ms var(--ease-paper);
  }
  .brand-icon-wrap::after {
    content: "";
    position: absolute;
    top: -30%;
    bottom: -30%;
    left: 0;
    width: 38%;
    pointer-events: none;
    background: linear-gradient(100deg, transparent, rgba(255, 255, 255, 0.65), transparent);
    filter: blur(2px);
    transform: translateX(-180%) skewX(-18deg);
  }
  .masthead .brand-icon-wrap img {
    display: block;
    width: 100%;
    height: 100%;
    border-radius: 10px;
    object-fit: cover;
  }
  @media (hover: hover) {
    .masthead .brandrow:hover .brand-icon-wrap,
    .brand-icon-wrap:hover {
      transform: scale(1.08) rotate(-2deg);
      box-shadow: 0 12px 24px -8px rgba(35, 32, 30, 0.24), 0 3px 0 rgba(35, 32, 30, 0.06);
    }
    .masthead .brandrow:hover .brand-icon-wrap::after,
    .brand-icon-wrap:hover::after {
      animation: fxSheen 240ms ease-out 1;
    }
  }
  .masthead .brand-stack {
    display: flex;
    flex-direction: column;
    line-height: 1.15;
  }
  .masthead .brand {
    font-family: var(--font-serif);
    font-weight: 800;
    font-size: 17px;
    letter-spacing: 0.06em;
    color: var(--ink1);
    display: inline-flex;
    align-items: center;
    gap: 5px;
  }
  .masthead .brand-en {
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: var(--leaf);
  }
  .sparkle-svg {
    width: 14px;
    height: 14px;
    color: var(--spark);
    flex-shrink: 0;
    vertical-align: middle;
    transform-origin: center;
    transition: transform 220ms var(--ease-paper), color 200ms ease;
  }
  @media (hover: hover) {
    .masthead .brandrow:hover .sparkle-svg,
    .section-head:hover .sparkle-svg {
      transform: rotate(45deg) scale(1.1);
      color: var(--ink2);
    }
  }

  h1 {
    font-family: var(--font-serif);
    font-size: clamp(22px, 3.2vw, 29px);
    line-height: 1.38;
    letter-spacing: 0.03em;
    margin: 16px 0 8px;
    font-weight: 800;
    text-wrap: balance;
    animation: titleEnter var(--dur-enter) var(--ease-paper) both;
  }

  /* 類 17 中文行長與斷行控制（避免連結斷裂與孤字） */
  .fact {
    color: var(--ink1-muted);
    font-size: 15px;
    line-height: 1.75;
    margin: 0;
    max-width: 44em;
    text-wrap: pretty;
  }
  .fact a {
    position: relative;
    overflow: hidden;
    color: var(--ink2-text);
    background: var(--card);
    text-decoration: none;
    border: 1.5px solid rgba(232, 147, 65, 0.45);
    border-radius: var(--r-pill);
    padding: 4px 12px;
    font-size: 13px;
    font-weight: 700;
    white-space: nowrap;
    display: inline-flex;
    align-items: center;
    gap: 5px;
    box-shadow: var(--shadow-sticker);
    transition: transform 200ms var(--ease-paper), background-color var(--dur-ui) var(--ease-paper), border-color var(--dur-ui) var(--ease-paper);
  }
  .fact a::after {
    content: "";
    position: absolute;
    top: -30%;
    bottom: -30%;
    left: 0;
    width: 34%;
    pointer-events: none;
    background: linear-gradient(100deg, transparent, rgba(255, 255, 255, 0.72), transparent);
    filter: blur(1.5px);
    transform: translateX(-180%) skewX(-18deg);
  }
  @media (hover: hover) {
    .fact a:hover {
      background-color: var(--ink2-tint);
      border-color: var(--ink2);
      transform: translateY(-2px);
    }
    .fact a:hover::after {
      animation: fxSheen 240ms ease-out 1;
    }
  }

  /* A7 直橫混排錨點（桌機直式右緣錨點，≤8 字） */
  .spine {
    writing-mode: vertical-rl;
    letter-spacing: 0.28em;
    font-size: 15px;
    line-height: 1.8;
    font-family: var(--font-serif);
    font-weight: 700;
    color: var(--ink1);
    padding: 4px 0 2px 12px;
    flex-shrink: 0;
    user-select: none;
  }
  .spine b {
    color: var(--ink2);
    font-weight: 700;
  }

  /* === 主角舞台：圓潤畫框＋固定高字幕條（一屏一主角） === */
  .player-frame {
    margin-top: 20px;
    border-radius: var(--r-lg);
    border: 2px solid var(--card);
    outline: 1.5px solid var(--ink1-rule-soft);
    background: var(--stage-bg);
    box-shadow: var(--shadow-stage);
    overflow: hidden;
    transform-origin: center center;
    transition: transform 220ms var(--ease-paper), box-shadow 220ms var(--ease-paper);
    will-change: transform;
  }
  .stage {
    position: relative;
    width: 100%;
    aspect-ratio: 16 / 9;
    background: var(--paper-soft);
  }
  .stage iframe,
  .stage #yt {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    border: 0;
  }
  .subtitle-bar {
    min-height: 96px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 5px;
    text-align: center;
    background: #FFFBF4;
    color: var(--stage-ink);
    font-weight: 700;
    line-height: 1.42;
    letter-spacing: 0.02em;
    white-space: pre-line;
    padding: 16px 22px;
    overflow: hidden;
    border-top: 2px dashed rgba(232, 147, 65, 0.25);
  }
  .subtitle-bar span {
    max-width: 92%;
    display: inline-block;
    text-wrap: balance;
    overflow-wrap: break-word;
    will-change: transform, opacity;
  }
  .subtitle-bar .sub-orig {
    font-size: 0.72em;
    font-weight: 500;
    line-height: 1.35;
    color: var(--ink1-muted);
    letter-spacing: 0.01em;
  }
  .subtitle-bar .sub-orig:empty {
    display: none;
  }
  /* enter-caption-bar：字幕切換／進場微升 10px→0 */
  .subtitle-bar .sub-enter {
    animation: captionRise 200ms var(--ease-paper) both;
  }

  /* === local 引導卡：file:// 直接開檔會被 YouTube 擋（錯誤 153），改走本機伺服器 === */
  .stage.is-local { aspect-ratio: auto; }
  .stage.is-local #yt { display: none; }
  .local-guide {
    padding: 26px 26px 22px;
    text-align: left;
    background: var(--ink2-tint);
  }
  .local-guide h2 {
    margin: 0 0 8px;
    font-size: 20px;
    line-height: 1.35;
    color: var(--ink1);
  }
  .local-guide h2 b { color: var(--ink2-text); }
  .local-guide p {
    margin: 0 0 14px;
    font-size: 15px;
    line-height: 1.6;
    color: var(--ink1-muted);
  }
  .local-guide ol {
    margin: 0 0 6px;
    padding-left: 22px;
    font-size: 15px;
    line-height: 1.65;
    color: var(--ink1);
  }
  .local-guide .cmd-row {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    align-items: stretch;
    margin: 10px 0 16px;
  }
  .local-guide code.cmd {
    flex: 1 1 260px;
    display: block;
    background: var(--ink1);
    color: #FDF4E6;
    border-radius: 12px;
    padding: 12px 14px;
    font-size: 13.5px;
    line-height: 1.55;
    white-space: pre-wrap;
    word-break: break-all;
  }
  .local-guide .copy-btn {
    flex: 0 0 auto;
    align-self: center;
    background: var(--ink2);
    border-color: transparent;
    color: #FFFFFF;
  }
  .local-guide .cmd-label {
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.04em;
    color: var(--ink2-text);
    margin-top: 14px;
  }
  .local-guide .local-note {
    margin: 4px 0 0;
    font-size: 13.5px;
  }

  /* === 操作控制列（圓潤膠囊分組 + 類 29 狀態雙編碼 + CLK-001/CLK-063） === */
  .bar {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    margin-top: 16px;
  }
  .bar-group {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
  }
  .bar-group.size-group {
    background: var(--paper-soft);
    border: 1.5px solid var(--ink1-rule-soft);
    border-radius: var(--r-pill);
    padding: 3px;
    box-shadow: inset 0 1px 2px rgba(35, 32, 30, 0.05);
  }
  button {
    font: inherit;
    min-height: 44px;
    cursor: pointer;
    color: var(--ink1);
    background: var(--card);
    border: 1.5px solid var(--ink1-rule);
    border-radius: var(--r-pill);
    padding: 8px 18px;
    font-size: 14px;
    font-weight: 700;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    box-shadow: var(--shadow-sticker);
    touch-action: manipulation;
    transition:
      transform 180ms var(--ease-paper),
      background-color var(--dur-ui) var(--ease-paper),
      border-color var(--dur-ui) var(--ease-paper),
      box-shadow var(--dur-ui) var(--ease-paper),
      color var(--dur-ui) var(--ease-paper);
  }
  .size-group button {
    border-color: transparent;
    background: transparent;
    box-shadow: none;
    padding: 8px 14px;
  }
  @media (hover: hover) {
    .size-group:hover button:not(:hover) {
      opacity: 0.48;
    }
    .size-group button:hover {
      background: var(--card);
      border-color: transparent;
      transform: translate3d(0, -2px, 0);
    }
  }
  button:hover {
    background: var(--paper-hover);
    border-color: rgba(35, 32, 30, 0.32);
    transform: translateY(-1px);
  }
  /* 貼紙按下回彈感 */
  button:active {
    transform: translateY(1px) scale(0.97);
    box-shadow: none;
    transition-duration: var(--dur-press);
  }
  button:focus-visible,
  a:focus-visible,
  .transcript li:focus-visible,
  .accordion-trigger:focus-visible {
    outline: 2px solid var(--ink2);
    outline-offset: 2px;
  }

  .bar button[aria-pressed="true"] {
    background: var(--ink2-tint);
    color: var(--ink2-text);
    border-color: var(--ink2);
  }
  .bar button[aria-pressed="true"]:hover {
    background: rgba(232, 147, 65, 0.24);
  }

  /* 雙編碼狀態點（開＝ink2 實心圓，關＝空心圓環） */
  .status-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    display: inline-block;
    flex-shrink: 0;
    background: transparent;
    border: 1.5px solid currentColor;
    transition: background-color var(--dur-ui) var(--ease-paper), border-color var(--dur-ui) var(--ease-paper);
  }
  .bar button[aria-pressed="true"] .status-dot {
    background: var(--ink2);
    border-color: var(--ink2);
  }

  .scale-readout {
    font-size: 13px;
    color: var(--ink1-muted);
    font-variant-numeric: tabular-nums;
    min-width: 3.5em;
    text-align: center;
    user-select: none;
  }

  .hint {
    color: var(--ink1-muted);
    font-size: 14px;
    line-height: 1.75;
    margin: 14px 0 0;
    max-width: 44em;
    text-wrap: pretty;
  }

  /* === 類 23 清單掃讀 + 類 28 分類髮絲線 === */
  .transcript-section {
    margin-top: 28px;
  }
  .section-head {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 10px;
  }
  .section-head h2 {
    margin: 0;
    font-family: var(--font-serif);
    font-size: 16px;
    font-weight: 700;
    letter-spacing: 0.14em;
    color: var(--ink1);
    flex-shrink: 0;
  }
  .section-head .hairline {
    flex: 1 1 auto;
    height: 1px;
    background: var(--ink1-rule);
    transform-origin: left center;
    animation: ruleGrow 240ms var(--ease-paper) 220ms both;
  }
  .section-head .count {
    font-size: 13px;
    color: var(--ink1-muted);
    font-variant-numeric: tabular-nums;
    flex-shrink: 0;
  }

  .transcript {
    margin: 0;
    padding: 0;
    list-style: none;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .transcript li {
    display: flex;
    gap: 14px;
    align-items: baseline;
    min-height: 46px;
    padding: 12px 16px;
    font-size: 15px;
    line-height: 1.7;
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: var(--r-md);
    cursor: pointer;
    position: relative;
    /* reading-highlight：左至右螢光底色掃過 */
    background-image: linear-gradient(var(--ink2-tint), var(--ink2-tint));
    background-repeat: no-repeat;
    background-size: 0% 100%;
    transition:
      background-size 240ms var(--ease-paper),
      background-color var(--dur-ui) var(--ease-paper),
      border-color var(--dur-ui) var(--ease-paper),
      opacity var(--dur-ui) var(--ease-paper),
      transform var(--dur-ui) var(--ease-paper);
  }
  /* hover-sibling-dim + 輕盈浮起 */
  @media (hover: hover) {
    .transcript:hover li:not(:hover) {
      opacity: 0.56;
    }
    .transcript li:hover {
      opacity: 1;
      background-color: var(--paper-hover);
      border-color: var(--ink1-rule-soft);
      transform: translate3d(4px, -1px, 0) scale(1.01);
      box-shadow: 0 6px 14px -10px rgba(35, 32, 30, 0.16);
    }
    .transcript li:hover time {
      background: var(--ink2-tint);
      color: var(--ink2-text);
    }
    .transcript li.now:hover time {
      background: var(--ink2);
      color: #FFFFFF;
    }
    .transcript li:hover .now-dot {
      opacity: 0.65;
      transform: scale(0.85);
    }
    .transcript li.now:hover .now-dot {
      opacity: 1;
      transform: scale(1.1);
    }
  }
  .transcript li:active {
    transform: scale(0.99);
    transition-duration: var(--dur-press);
  }
  .transcript time {
    color: var(--ink1-muted);
    font-size: 12px;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
    min-width: 44px;
    text-align: center;
    padding: 2px 7px;
    border-radius: var(--r-pill);
    background: var(--paper-soft);
    flex-shrink: 0;
    transition: background-color var(--dur-ui) var(--ease-paper), color var(--dur-ui) var(--ease-paper);
  }
  .transcript .line-body {
    flex: 1 1 auto;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }
  .transcript .line-text {
    display: block;
  }
  .transcript .line-orig {
    display: block;
    font-size: 13px;
    line-height: 1.5;
    font-weight: 400;
    color: var(--ink1-muted);
  }
  .transcript[data-mode="zh"] .line-orig {
    display: none;
  }
  .transcript[data-mode="orig"] .line-text {
    display: none;
  }
  .transcript[data-mode="orig"] .line-orig {
    font-size: 15px;
    line-height: 1.7;
    color: var(--ink1);
  }
  /* 雙編碼右側圓點（零左線，零左線） */
  .transcript .now-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: var(--ink2);
    border: 2px solid #FFFFFF;
    box-shadow: 0 0 0 1.5px rgba(232, 147, 65, 0.4);
    flex-shrink: 0;
    align-self: center;
    opacity: 0;
    transform: scale(0.3);
    transition: opacity var(--dur-ui) var(--ease-paper), transform 220ms var(--ease-paper);
  }

  /* text-sync-highlight：播放中 ±1 行外微微退後，焦點自然集中 */
  .transcript.has-active li { opacity: 0.72; }
  .transcript.has-active li.near { opacity: 0.9; }
  .transcript.has-active li.now {
    opacity: 1;
    background-size: 100% 100%;
    font-weight: 700;
  }
  .transcript li.now time {
    background: var(--ink2);
    color: #FFFFFF;
  }
  .transcript li.now .now-dot {
    opacity: 1;
    transform: scale(1);
  }

  /* click-echo-confirm：點擊單次 220ms 回聲確認 */
  .echo-confirm {
    animation: clickEcho 220ms var(--ease-paper) 1;
  }

  /* === accordion-height：圓潤卡片＋0fr→1fr 240ms 平滑摺疊 === */
  .editorial-accordion {
    margin-top: 26px;
    background: var(--card);
    border: 1.5px solid var(--ink1-rule-soft);
    border-radius: var(--r-lg);
    padding: 4px 20px;
    box-shadow: var(--shadow-sticker);
  }
  .accordion-trigger {
    width: 100%;
    min-height: 46px;
    padding: 12px 2px;
    border: 0;
    border-radius: var(--r-md);
    background: transparent;
    box-shadow: none;
    color: var(--ink2-text);
    font-size: 14px;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: space-between;
    text-align: left;
  }
  .accordion-trigger:hover {
    background: transparent;
    color: var(--ink1);
    transform: none;
  }
  .accordion-trigger:active {
    transform: none;
    box-shadow: none;
  }
  .accordion-chevron {
    width: 16px;
    height: 16px;
    flex-shrink: 0;
    transition: transform var(--dur-panel) var(--ease-paper);
  }
  .accordion-trigger[aria-expanded="true"] .accordion-chevron {
    transform: rotate(180deg);
  }
  .accordion-panel {
    display: grid;
    grid-template-rows: 0fr;
    transition: grid-template-rows var(--dur-panel) var(--ease-paper);
  }
  .accordion-panel.is-open {
    grid-template-rows: 1fr;
  }
  .accordion-inner {
    overflow: hidden;
    min-height: 0;
  }
  .accordion-inner p {
    margin: 0 0 14px;
    color: var(--ink1-muted);
    font-size: 14px;
    line-height: 1.8;
    max-width: 44em;
    text-wrap: pretty;
  }

  .vnote {
    color: var(--ink1-muted);
    font-size: 13px;
    line-height: 1.75;
    margin-top: 28px;
    text-wrap: pretty;
  }

  /* === Keyframes（全一次落定定格，零無限循環） === */
  @keyframes titleEnter {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
  }
  @keyframes ruleGrow {
    from { transform: scaleX(0); }
    to { transform: scaleX(1); }
  }
  @keyframes captionRise {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
  }
  @keyframes clickEcho {
    0% { opacity: 1; }
    50% { opacity: 0.55; }
    100% { opacity: 1; }
  }

  /* silk-hover-sheen keyframe */
  @keyframes fxSheen {
    to { transform: translateX(380%) skewX(-18deg); }
  }

  /* === 手機響應式（390×844 實測標準；A7 直式錨點轉橫置頂） === */
  @media (max-width: 640px) {
    .lang-switch { justify-content: stretch; }
    .lang-group { width: 100%; }
    .lang-group button { flex: 1 1 0; padding: 8px 6px; }
    .masthead {
      flex-direction: column-reverse;
      gap: 8px;
      padding-bottom: 14px;
    }
    .spine {
      writing-mode: horizontal-tb;
      letter-spacing: 0.2em;
      font-size: 13px;
      line-height: 1.4;
      padding: 0;
    }
    h1 {
      margin: 12px 0 8px;
    }
    .subtitle-bar {
      min-height: 80px;
      padding: 10px 14px;
    }
    .bar {
      flex-direction: column;
      align-items: stretch;
    }
    .bar-group {
      width: 100%;
    }
    .bar-group > button {
      flex: 1 1 auto;
    }
    .transcript li {
      padding: 12px 14px;
      gap: 10px;
    }
  }

  /* === Reduced Motion：全部直達終態 === */
  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
      animation-duration: 0.01ms !important;
      animation-iteration-count: 1 !important;
      transition-duration: 0.01ms !important;
    }
    .subtitle-bar span.sub-enter { animation: none !important; }
    .scroll-progress { transition: none !important; }
  }
</style>
</head>
<body>
<div class="scroll-progress" id="scrollProgress" aria-hidden="true"></div>

<main>
  <div class="lang-switch">
    <div class="lang-group" role="group" id="langGroup" aria-label="語言">
      <button type="button" data-lang="zh" aria-pressed="true">繁中</button>
      <button type="button" data-lang="en" aria-pressed="false">EN</button>
      <button type="button" data-lang="vi" aria-pressed="false">Tiếng Việt</button>
    </div>
  </div>
  <header class="masthead">
    <div class="masthead-main">
      <div class="brandrow">
      <div class="brand-icon-wrap"><img src="__ICON__" alt="趕橘 Hustle Orange icon" data-i18n-alt="iconAlt"></div>
      <div class="brand-stack">
        <span class="brand">趕橘<svg class="sparkle-svg" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2l2.4 6.6L21 11l-6.6 2.4L12 20l-2.4-6.6L3 11l6.6-2.4z"/></svg></span>
        <span class="brand-en">Hustle Orange</span>
      </div>
      </div>
      <h1>__TITLE__</h1>
      <p class="fact"><a href="https://youtu.be/__VIDEO_ID__" target="_blank" rel="noopener" data-i18n="origLink">原片在 YouTube</a></p>
    </div>
    <div class="spine" aria-hidden="true" data-i18n-html="spine">趕在<b>字幕</b>之前</div>
  </header>

  <section class="player-frame" aria-label="影片與中文字幕播放區" data-i18n-aria="playerAria">
    <div class="stage" id="stage">
      <div id="yt"></div>
      <div class="local-guide" id="localGuide" hidden>
        <h2 data-i18n-html="guideTitle">這樣開，YouTube 會擋下來（<b>錯誤 153</b>）</h2>
        <p data-i18n-html="guideIntro">你現在是直接雙擊檔案開啟（file://），YouTube 不讓嵌入播放器在這種開法下播，畫面只會黑掉。最省事：<b>把這個檔案丟給你的 AI，叫它跑 cli.py serve 就好</b>，它會起本機伺服器並給你連結。想自己開的話，照下面手動指令：</p>
        <ol>
          <li data-i18n="guideStep1">打開終端機（Mac）或 PowerShell（Windows），貼上下面對應的指令按 Enter</li>
          <li><span data-i18n="guideStep2">瀏覽器開</span> <b id="localUrl">http://localhost:8000/</b></li>
          <li data-i18n="guideStep3">看完回終端機按 Ctrl+C 關掉伺服器</li>
        </ol>
        <div class="cmd-label">Mac / Linux</div>
        <div class="cmd-row">
          <code class="cmd" id="cmdMac"></code>
          <button class="copy-btn" type="button" data-copy="cmdMac" data-i18n="copyBtn">複製指令</button>
        </div>
        <div class="cmd-label">Windows（PowerShell）</div>
        <div class="cmd-row">
          <code class="cmd" id="cmdWin"></code>
          <button class="copy-btn" type="button" data-copy="cmdWin" data-i18n="copyBtn">複製指令</button>
        </div>
        <p class="local-note" data-i18n="guideNote">不想打指令，也可以把這個檔案放到任何網頁空間（GitHub Pages 等）用 https 開，同樣不會被擋。</p>
      </div>
    </div>
    <div class="subtitle-bar" id="sub" aria-live="polite"><span id="subText"></span><span id="subOrig" class="sub-orig"></span></div>
  </section>

  <div class="bar" role="toolbar" aria-label="字幕控制" data-i18n-aria="toolbarAria">
    <div class="bar-group">
      <button id="toggle" type="button" aria-pressed="true">
        <span class="status-dot" aria-hidden="true"></span>
        <span id="toggleLabel">字幕：開</span>
      </button>
      <button id="bilingual" type="button" aria-pressed="false" hidden>
        <span class="status-dot" aria-hidden="true"></span>
        <span id="bilingualLabel">雙語：中文</span>
      </button>
    </div>
    <div class="bar-group size-group">
      <button id="smaller" type="button" aria-label="縮小字幕字體" data-i18n-aria="smallerAria">A−</button>
      <span class="scale-readout" id="scaleReadout" aria-live="polite">100%</span>
      <button id="bigger" type="button" aria-label="放大字幕字體" data-i18n-aria="biggerAria">A+</button>
    </div>
  </div>

  <p class="hint" data-i18n="hint">建議關閉 YouTube CC，點字幕可跳轉。</p>

  <section class="transcript-section" aria-labelledby="transcriptHeading">
    <div class="section-head">
      <h2 id="transcriptHeading"><svg class="sparkle-svg" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2l2.4 6.6L21 11l-6.6 2.4L12 20l-2.4-6.6L3 11l6.6-2.4z"/></svg> <span data-i18n="transcriptHeading">字幕稿</span></h2>
      <span class="hairline" aria-hidden="true"></span>
      <span class="count" id="segCount">__SEG_COUNT__ 段</span>
    </div>
    <ol class="transcript" id="transcript" aria-label="字幕稿" data-i18n-aria="transcriptHeading"></ol>
  </section>

  <section class="editorial-accordion" aria-label="字幕來源說明" data-i18n-aria="accAria">
    <button class="accordion-trigger" id="accTrigger" type="button" aria-expanded="false" aria-controls="accPanel">
      <span data-i18n="accTitle">字幕怎麼來的</span>
      <svg class="accordion-chevron" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <path d="M4 6l4 4 4-4"/>
      </svg>
    </button>
    <div class="accordion-panel" id="accPanel" role="region" aria-labelledby="accTrigger">
      <div class="accordion-inner">
        <p data-i18n="accBody">韓文燒錄字幕由本機 OCR 讀取、合併時間段後整批翻譯，選手名與英雄名照詞彙庫。不是官方字幕，少數句子可能有誤讀；時間軸精度約 0.5 秒。</p>
      </div>
    </div>
  </section>

</main>


<script>
'use strict';
const VIDEO_ID = '__VIDEO_ID__';
const SEGMENTS = __SEGMENTS__;
const stage = document.getElementById('stage');
const sub = document.getElementById('sub');
const subText = document.getElementById('subText');
const subOrig = document.getElementById('subOrig');
const bilingualBtn = document.getElementById('bilingual');
const bilingualLabel = document.getElementById('bilingualLabel');
const list = document.getElementById('transcript');
const scaleReadout = document.getElementById('scaleReadout');
const segCount = document.getElementById('segCount');
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

/* === 介面三語 i18n（zh/en/vi）：只翻介面字串，字幕內容與影片標題不翻。
   預設繁中；?lang= 優先，其次 localStorage 記憶（file:// 相容，失敗就忽略） === */
const PAGE_TITLE = __TITLE_JSON__;
const I18N = {
  zh: {
    docTitleSuffix: '｜趕橘 Hustle Orange 中文字幕播放頁',
    langAria: '語言',
    iconAlt: '趕橘 Hustle Orange icon',
    origLink: '原片在 YouTube',
    spine: '趕在<b>字幕</b>之前',
    playerAria: '影片與中文字幕播放區',
    guideTitle: '這樣開，YouTube 會擋下來（<b>錯誤 153</b>）',
    guideIntro: '你現在是直接雙擊檔案開啟（file://），YouTube 不讓嵌入播放器在這種開法下播，畫面只會黑掉。最省事：<b>把這個檔案丟給你的 AI，叫它跑 cli.py serve 就好</b>，它會起本機伺服器並給你連結。想自己開的話，照下面手動指令：',
    guideStep1: '打開終端機（Mac）或 PowerShell（Windows），貼上下面對應的指令按 Enter',
    guideStep2: '瀏覽器開',
    guideStep3: '看完回終端機按 Ctrl+C 關掉伺服器',
    copyBtn: '複製指令',
    copiedBtn: '已複製',
    guideNote: '不想打指令，也可以把這個檔案放到任何網頁空間（GitHub Pages 等）用 https 開，同樣不會被擋。',
    dirPlaceholder: '檔案所在資料夾',
    filePlaceholder: '播放頁.html',
    toolbarAria: '字幕控制',
    toggleOn: '字幕：開',
    toggleOff: '字幕：關',
    modeZh: '雙語：中文',
    modeBoth: '雙語：中＋原',
    modeOrig: '雙語：原文',
    smallerAria: '縮小字幕字體',
    biggerAria: '放大字幕字體',
    hint: '建議關閉 YouTube CC，點字幕可跳轉。',
    transcriptHeading: '字幕稿',
    segCount: '{n} 段',
    accAria: '字幕來源說明',
    accTitle: '字幕怎麼來的',
    accBody: '韓文燒錄字幕由本機 OCR 讀取、合併時間段後整批翻譯，選手名與英雄名照詞彙庫。不是官方字幕，少數句子可能有誤讀；時間軸精度約 0.5 秒。',
  },
  en: {
    docTitleSuffix: ' | Hustle Orange subtitle player',
    langAria: 'Language',
    iconAlt: 'Hustle Orange icon',
    origLink: 'Watch the original on YouTube',
    spine: 'Subtitle <b>hustle</b>',
    playerAria: 'Video and subtitle player',
    guideTitle: 'Opening it this way gets blocked by YouTube (<b>error 153</b>)',
    guideIntro: 'You opened this file by double-clicking it (file://), and YouTube won’t let the embedded player run that way — you’d just get a black screen. Easiest fix: <b>hand this file to your AI and ask it to run cli.py serve</b>; it will start a local server and give you a link. Prefer to do it yourself? Use the manual commands below:',
    guideStep1: 'Open Terminal (Mac) or PowerShell (Windows), paste the matching command below, and press Enter',
    guideStep2: 'Open in your browser:',
    guideStep3: 'When you’re done, go back to the terminal and press Ctrl+C to stop the server',
    copyBtn: 'Copy command',
    copiedBtn: 'Copied',
    guideNote: 'Don’t feel like typing commands? You can also put this file on any web host (GitHub Pages, etc.) and open it over https — that works too.',
    dirPlaceholder: 'folder containing this file',
    filePlaceholder: 'player.html',
    toolbarAria: 'Subtitle controls',
    toggleOn: 'Subtitles: On',
    toggleOff: 'Subtitles: Off',
    modeZh: 'Dual: Translation',
    modeBoth: 'Dual: Both',
    modeOrig: 'Dual: Original',
    smallerAria: 'Smaller subtitle text',
    biggerAria: 'Larger subtitle text',
    hint: 'Tip: turn off YouTube CC. Tap a subtitle line to jump to that moment.',
    transcriptHeading: 'Transcript',
    segCount: '{n} lines',
    accAria: 'About these subtitles',
    accTitle: 'How these subtitles were made',
    accBody: 'The burned-in Korean captions were read locally with OCR, merged into timed segments, then translated in one batch, with player and champion names matched to a glossary. These are not official subtitles, so a few lines may be misread; timing is accurate to about 0.5 seconds.',
  },
  vi: {
    docTitleSuffix: ' | Trang phát phụ đề Hustle Orange',
    langAria: 'Ngôn ngữ',
    iconAlt: 'Biểu tượng Hustle Orange',
    origLink: 'Xem video gốc trên YouTube',
    spine: 'Đuổi <b>phụ đề</b>',
    playerAria: 'Khu vực phát video và phụ đề',
    guideTitle: 'Mở theo cách này sẽ bị YouTube chặn (<b>lỗi 153</b>)',
    guideIntro: 'Bạn đang mở tệp này bằng cách nhấp đúp (file://), và YouTube không cho trình phát nhúng chạy theo cách đó — màn hình sẽ chỉ đen thui. Cách dễ nhất: <b>gửi tệp này cho AI của bạn và bảo nó chạy cli.py serve</b>, nó sẽ khởi động máy chủ cục bộ và đưa bạn liên kết. Muốn tự mở thì dùng các lệnh thủ công bên dưới:',
    guideStep1: 'Mở Terminal (Mac) hoặc PowerShell (Windows), dán lệnh tương ứng bên dưới rồi nhấn Enter',
    guideStep2: 'Mở trình duyệt tại:',
    guideStep3: 'Xem xong, quay lại cửa sổ lệnh và nhấn Ctrl+C để tắt máy chủ',
    copyBtn: 'Sao chép lệnh',
    copiedBtn: 'Đã sao chép',
    guideNote: 'Không muốn gõ lệnh? Bạn cũng có thể đưa tệp này lên bất kỳ không gian web nào (GitHub Pages chẳng hạn) rồi mở bằng https, cũng không bị chặn.',
    dirPlaceholder: 'thư mục chứa tệp này',
    filePlaceholder: 'trang-phat.html',
    toolbarAria: 'Điều khiển phụ đề',
    toggleOn: 'Phụ đề: Bật',
    toggleOff: 'Phụ đề: Tắt',
    modeZh: 'Song ngữ: Bản dịch',
    modeBoth: 'Song ngữ: Cả hai',
    modeOrig: 'Song ngữ: Bản gốc',
    smallerAria: 'Giảm cỡ chữ phụ đề',
    biggerAria: 'Tăng cỡ chữ phụ đề',
    hint: 'Mẹo: hãy tắt CC của YouTube. Chạm vào một dòng phụ đề để nhảy tới đoạn đó.',
    transcriptHeading: 'Bản phụ đề',
    segCount: '{n} đoạn',
    accAria: 'Về nguồn phụ đề',
    accTitle: 'Phụ đề này được tạo như thế nào',
    accBody: 'Phụ đề tiếng Hàn cháy sẵn trong video được đọc bằng OCR ngay trên máy, gộp thành các đoạn có mốc thời gian rồi dịch cả loạt; tên tuyển thủ và tướng được đối chiếu theo bảng thuật ngữ. Đây không phải phụ đề chính thức nên một vài câu có thể bị đọc sai; mốc thời gian chính xác khoảng 0,5 giây.',
  },
};
const LANG_HTML = { zh: 'zh-Hant', en: 'en', vi: 'vi' };
let uiLang = 'zh';
function t(key) {
  return (I18N[uiLang] && I18N[uiLang][key]) || I18N.zh[key] || key;
}
function modeLabel(mode) {
  return t(mode === 'both' ? 'modeBoth' : mode === 'orig' ? 'modeOrig' : 'modeZh');
}
let enabled = true;
let subMode = 'zh';
function applyLang(lang) {
  if (!I18N[lang]) lang = 'zh';
  uiLang = lang;
  document.documentElement.lang = LANG_HTML[lang];
  document.title = PAGE_TITLE + t('docTitleSuffix');
  document.querySelectorAll('[data-i18n]').forEach((el) => { el.textContent = t(el.dataset.i18n); });
  document.querySelectorAll('[data-i18n-html]').forEach((el) => { el.innerHTML = t(el.dataset.i18nHtml); });
  document.querySelectorAll('[data-i18n-aria]').forEach((el) => { el.setAttribute('aria-label', t(el.dataset.i18nAria)); });
  document.querySelectorAll('[data-i18n-alt]').forEach((el) => { el.setAttribute('alt', t(el.dataset.i18nAlt)); });
  const langGroup = document.getElementById('langGroup');
  if (langGroup) {
    langGroup.setAttribute('aria-label', t('langAria'));
    langGroup.querySelectorAll('[data-lang]').forEach((btn) => {
      btn.setAttribute('aria-pressed', String(btn.dataset.lang === lang));
    });
  }
  const toggleLabelEl = document.getElementById('toggleLabel');
  if (toggleLabelEl) toggleLabelEl.textContent = t(enabled ? 'toggleOn' : 'toggleOff');
  if (bilingualLabel) bilingualLabel.textContent = modeLabel(subMode);
  if (segCount) segCount.textContent = t('segCount').replace('{n}', SEGMENTS.length);
  if (typeof fillLocalGuide === 'function') fillLocalGuide();
  try { localStorage.setItem('hustle-orange-lang', lang); } catch (e) {}
}
window.__applyLang = applyLang;
document.querySelectorAll('#langGroup [data-lang]').forEach((btn) => {
  btn.addEventListener('click', () => applyLang(btn.dataset.lang));
});


/* local 引導：file:// 直接開檔時 YouTube 嵌入會被擋（錯誤 153），
   顯示引導卡並帶入這支檔案的實際資料夾路徑，指令可直接複製 */
const IS_FILE = location.protocol === 'file:';
function fillLocalGuide() {
  if (!IS_FILE) return;
  const rawPath = decodeURIComponent(location.pathname || '');
  const slash = rawPath.lastIndexOf('/');
  const dir = slash > 0 ? rawPath.slice(0, slash) : '';
  const fileName = slash >= 0 ? rawPath.slice(slash + 1) : '';
  const winDir = dir.replace(/^\//, '').replace(/\//g, '\\');
  document.getElementById('cmdMac').textContent =
    'cd "' + (dir || t('dirPlaceholder')) + '"\npython3 -m http.server 8000';
  document.getElementById('cmdWin').textContent =
    'cd "' + (winDir || t('dirPlaceholder')) + '"\npy -m http.server 8000';
  document.getElementById('localUrl').textContent =
    'http://localhost:8000/' + encodeURIComponent(fileName || t('filePlaceholder'));
}
if (IS_FILE) {
  const guide = document.getElementById('localGuide');
  stage.classList.add('is-local');
  guide.hidden = false;
  fillLocalGuide();
  guide.querySelectorAll('[data-copy]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const text = document.getElementById(btn.dataset.copy).textContent;
      try {
        await navigator.clipboard.writeText(text);
      } catch (e) {
        const ta = document.createElement('textarea');
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        ta.remove();
      }
      btn.textContent = t('copiedBtn');
      setTimeout(() => { btn.textContent = t('copyBtn'); }, 1600);
    });
  });
}

/* 雙語字幕準備：每個 segment 可選填 orig（或 src / en / ko）欄位，無原文時自動隱藏雙語切換鈕 */
function getOrigText(s) {
  return (s && (s.orig || s.src || s.en || s.ko)) || '';
}
const hasBilingual = SEGMENTS.some(s => getOrigText(s));
const MODE_LABELS = { zh: true, both: true, orig: true };

let scale = 1;
let fakeTime = null;
let player = null;
let isPlaying = false;
let rafId = null;
let lastText = '';
let lastOrig = '';
let nowIdx = -1;

list.dataset.mode = subMode;
if (hasBilingual && bilingualBtn) {
  bilingualBtn.hidden = false;
}

function fit() {
  const base = Math.min(28, Math.max(16, stage.clientWidth * 0.024));
  sub.style.fontSize = (base * scale) + 'px';
  if (scaleReadout) scaleReadout.textContent = Math.round(scale * 100) + '%';
}
new ResizeObserver(fit).observe(stage);
fit();

function activeSegmentsAt(t) {
  return SEGMENTS.filter(s => t >= s.start && t < s.end)
    .sort((a, b) => (a.kind === 'caption' ? 0 : 1) - (b.kind === 'caption' ? 0 : 1));
}
function subtitleAt(t) {
  return activeSegmentsAt(t).map(s => s.text).join('\n');
}
function origSubtitleAt(t) {
  return activeSegmentsAt(t).map(getOrigText).filter(Boolean).join('\n');
}
window.__subtitleAt = subtitleAt;
window.__origSubtitleAt = origSubtitleAt;

function triggerEcho(el) {
  if (!el || reducedMotion) return;
  el.classList.remove('echo-confirm');
  void el.offsetWidth;
  el.classList.add('echo-confirm');
}

const items = SEGMENTS.map((s) => {
  const li = document.createElement('li');
  li.tabIndex = 0;
  li.setAttribute('role', 'button');
  const m = Math.floor(s.start / 60), sec = Math.floor(s.start % 60);
  const ts = m + ':' + String(sec).padStart(2, '0');
  const timeEl = document.createElement('time');
  timeEl.textContent = ts;
  const bodyEl = document.createElement('div');
  bodyEl.className = 'line-body';
  const textEl = document.createElement('span');
  textEl.className = 'line-text';
  textEl.textContent = s.text;
  bodyEl.appendChild(textEl);
  const origStr = getOrigText(s);
  if (origStr) {
    const origEl = document.createElement('span');
    origEl.className = 'line-orig';
    origEl.textContent = origStr;
    bodyEl.appendChild(origEl);
  }
  const dotEl = document.createElement('span');
  dotEl.className = 'now-dot';
  dotEl.setAttribute('aria-hidden', 'true');
  li.append(timeEl, bodyEl, dotEl);

  const jump = () => {
    if (player && player.seekTo) {
      player.seekTo(s.start, true);
      player.playVideo();
    }
    fakeTime = s.start;
    renderAt(s.start);
    triggerEcho(timeEl);
  };
  li.addEventListener('click', jump);
  li.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      jump();
    }
  });
  list.appendChild(li);
  return li;
});

function syncTranscript(t) {
  const idx = (t === null) ? -1 : SEGMENTS.findIndex(s => t >= s.start && t < s.end);
  if (idx === nowIdx) return;
  nowIdx = idx;
  list.classList.toggle('has-active', idx >= 0);
  items.forEach((li, i) => {
    const isNow = i === idx;
    const isNear = idx >= 0 && Math.abs(i - idx) === 1;
    li.classList.toggle('now', isNow);
    li.classList.toggle('near', isNear);
    if (isNow) li.setAttribute('aria-current', 'true');
    else li.removeAttribute('aria-current');
  });
}

function renderAt(t) {
  const showZh = enabled && t !== null && (subMode === 'zh' || subMode === 'both');
  const showOrig = enabled && t !== null && hasBilingual && (subMode === 'both' || subMode === 'orig');
  const text = showZh ? subtitleAt(t) : '';
  const orig = showOrig ? origSubtitleAt(t) : '';
  if (text !== lastText) {
    lastText = text;
    subText.textContent = text;
    if (text && !reducedMotion) {
      subText.classList.remove('sub-enter');
      void subText.offsetWidth;
      subText.classList.add('sub-enter');
    }
  }
  if (orig !== lastOrig) {
    lastOrig = orig;
    subOrig.textContent = orig;
    if (orig && !reducedMotion) {
      subOrig.classList.remove('sub-enter');
      void subOrig.offsetWidth;
      subOrig.classList.add('sub-enter');
    }
  }
  syncTranscript(t);
}

function setSubMode(mode) {
  if (!MODE_LABELS[mode]) return;
  subMode = mode;
  list.dataset.mode = hasBilingual ? mode : 'zh';
  if (bilingualBtn && bilingualLabel) {
    bilingualLabel.textContent = modeLabel(mode);
    bilingualBtn.setAttribute('aria-pressed', String(mode !== 'zh'));
  }
  let nowT = fakeTime;
  if (nowT === null && player && player.getCurrentTime) {
    try { nowT = player.getCurrentTime(); } catch (e) { nowT = null; }
  }
  renderAt(nowT);
}
window.__setSubMode = setSubMode;

/* no-boil-freeze：僅播放中跑 rAF，暫停或閒置立刻停掉（0 idle mutations） */
function stopLoop() {
  if (rafId !== null) {
    cancelAnimationFrame(rafId);
    rafId = null;
  }
}
function tick() {
  let nowT = fakeTime;
  if (nowT === null && player && player.getCurrentTime) {
    try { nowT = player.getCurrentTime(); } catch (e) { nowT = null; }
  }
  renderAt(nowT);
  if (isPlaying) {
    rafId = requestAnimationFrame(tick);
  } else {
    rafId = null;
  }
}
function startLoop() {
  if (rafId === null) rafId = requestAnimationFrame(tick);
}

window.__setFakeTime = (t) => {
  fakeTime = t;
  renderAt(t);
};

const params = new URLSearchParams(location.search);
const startAt = parseFloat(params.get('t')) || 0;
(function initLang() {
  let lang = params.get('lang');
  if (!I18N[lang]) {
    try { lang = localStorage.getItem('hustle-orange-lang'); } catch (e) { lang = null; }
  }
  applyLang(I18N[lang] ? lang : 'zh');
})();
if (hasBilingual) {
  const modeParam = params.get('mode');
  if (modeParam && MODE_LABELS[modeParam]) setSubMode(modeParam);
  else if (params.get('bilingual') === '1') setSubMode('both');
}
if (params.has('fake')) {
  fakeTime = parseFloat(params.get('fake')) || 0;
  renderAt(fakeTime);
}

window.onYouTubeIframeAPIReady = function () {
  player = new YT.Player('yt', {
    videoId: VIDEO_ID,
    playerVars: { rel: 0, playsinline: 1, cc_load_policy: 0, start: Math.floor(startAt) },
    events: {
      onReady: (e) => {
        if (startAt) e.target.seekTo(startAt, true);
        if (fakeTime !== null) renderAt(fakeTime);
      },
      onStateChange: (e) => {
        if (window.YT && e.data === YT.PlayerState.PLAYING) {
          fakeTime = null;
          isPlaying = true;
          startLoop();
        } else {
          isPlaying = false;
          stopLoop();
          if (player && player.getCurrentTime) {
            try { renderAt(player.getCurrentTime()); } catch (err) {}
          }
        }
      },
    },
  });
};
if (!IS_FILE) {
  const tag = document.createElement('script');
  tag.src = 'https://www.youtube.com/iframe_api';
  document.head.appendChild(tag);
}

const toggle = document.getElementById('toggle');
const toggleLabel = document.getElementById('toggleLabel');
toggle.addEventListener('click', () => {
  enabled = !enabled;
  toggleLabel.textContent = t(enabled ? 'toggleOn' : 'toggleOff');
  toggle.setAttribute('aria-pressed', String(enabled));
  triggerEcho(toggle.querySelector('.status-dot'));
  let nowT = fakeTime;
  if (nowT === null && player && player.getCurrentTime) {
    try { nowT = player.getCurrentTime(); } catch (e) { nowT = null; }
  }
  renderAt(nowT);
});

if (bilingualBtn) {
  bilingualBtn.addEventListener('click', () => {
    const order = ['zh', 'both', 'orig'];
    const next = order[(order.indexOf(subMode) + 1) % order.length];
    setSubMode(next);
    triggerEcho(bilingualBtn.querySelector('.status-dot'));
  });
}

document.getElementById('smaller').addEventListener('click', () => {
  scale = Math.max(0.6, +(scale - 0.15).toFixed(2));
  fit();
  triggerEcho(scaleReadout);
});
document.getElementById('bigger').addEventListener('click', () => {
  scale = Math.min(1.8, +(scale + 0.15).toFixed(2));
  fit();
  triggerEcho(scaleReadout);
});

/* hover-tilt-shadow（柔和 ≤1.8deg，僅在字幕條區觸發，hover:none 與 reduced-motion 自動停用） */
const playerFrame = document.querySelector('.player-frame');
const canHover = window.matchMedia('(hover: hover)').matches;
if (playerFrame && sub && canHover && !reducedMotion) {
  sub.addEventListener('pointermove', (e) => {
    const r = playerFrame.getBoundingClientRect();
    const nx = (e.clientX - r.left) / r.width - 0.5;
    const ny = (e.clientY - r.top) / r.height - 0.5;
    playerFrame.style.transform =
      `perspective(900px) rotateY(${(nx * 3.2).toFixed(2)}deg) rotateX(${(-ny * 2.2).toFixed(2)}deg)`;
    playerFrame.style.boxShadow =
      `${(-nx * 10).toFixed(1)}px ${(-ny * 8 + 14).toFixed(1)}px 28px -16px rgba(35, 32, 30, 0.16), 0 4px 0 rgba(35, 32, 30, 0.05)`;
  });
  sub.addEventListener('pointerleave', () => {
    playerFrame.style.transform = '';
    playerFrame.style.boxShadow = '';
  });
}

/* accordion-height */
const accTrigger = document.getElementById('accTrigger');
const accPanel = document.getElementById('accPanel');
accTrigger.addEventListener('click', () => {
  const open = accTrigger.getAttribute('aria-expanded') === 'true';
  accTrigger.setAttribute('aria-expanded', String(!open));
  accPanel.classList.toggle('is-open', !open);
});

/* progress-transform：scroll 標 dirty、rAF 單幀一次，未變不寫 DOM */
const progressBar = document.getElementById('scrollProgress');
let scrollDirty = false;
let lastProgress = -1;
function updateScrollProgress() {
  scrollDirty = false;
  const maxScroll = document.documentElement.scrollHeight - window.innerHeight;
  if (maxScroll <= 16) {
    if (lastProgress !== -2) {
      lastProgress = -2;
      progressBar.classList.remove('visible');
      progressBar.style.transform = 'scaleX(0)';
    }
    return;
  }
  const p = Math.min(1, Math.max(0, window.scrollY / maxScroll));
  if (Math.abs(p - lastProgress) > 0.001) {
    lastProgress = p;
    progressBar.classList.add('visible');
    progressBar.style.transform = 'scaleX(' + p.toFixed(4) + ')';
  }
}
function onScrollOrResize() {
  if (!scrollDirty) {
    scrollDirty = true;
    requestAnimationFrame(updateScrollProgress);
  }
}
window.addEventListener('scroll', onScrollOrResize, { passive: true });
window.addEventListener('resize', onScrollOrResize, { passive: true });
updateScrollProgress();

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

</body>
</html>
"""



def _icon_data_uri() -> str:
    """趕橘正式 icon（奔跑橘子）128px as data URI (favicon + header), empty if icon file absent."""
    import base64
    here = os.path.dirname(os.path.abspath(__file__))
    for cand in (os.path.join(here, "..", "icon", "hustle-orange-128.png"),
                 os.path.join(here, "icon", "hustle-orange-128.png")):
        if os.path.exists(cand):
            with open(cand, "rb") as f:
                return "data:image/png;base64," + base64.b64encode(f.read()).decode()
    return "data:,"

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
    icon_uri = _icon_data_uri()
    page = (TEMPLATE.replace("__TITLE_JSON__",
                             json.dumps(title, ensure_ascii=False).replace("</", "<\\/"))
            .replace("__TITLE__", html.escape(title))
            .replace("__ICON__", icon_uri)
            .replace("__VIDEO_ID__", video_id)
            .replace("__SEG_COUNT__", str(len(data)))
            .replace("__SEGMENTS__",
                     json.dumps(data, ensure_ascii=False).replace("</", "<\\/")))
    with open(path, "w", encoding="utf-8") as f:
        f.write(page)
    return len(data)


def _main() -> int:
    ap = argparse.ArgumentParser(description="趕橘 Hustle Orange：產生自製播放頁（YouTube 內嵌＋影片下方中文字幕條）")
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
