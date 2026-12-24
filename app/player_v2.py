"""趕橘 Hustle Orange — 播放頁產生器（解耦版，2026-12-24 供稿最新版定為正本）。

模板層/樣式層/行為層是獨立檔案，Python 只注入數據、build 組回單檔：
  app/player_template/template.html  骨架（佔位符）
  app/player_template/body.html      HTML 結構（歷史列/NAV/舞台/字幕條/控制列/字幕總覽）
  app/player_template/player.css     樣式 token（NEBULA --shadow-stage、THETA 動效預算）
  app/player_template/boot.js        head 早期主題套用（不閃爍）
  app/player_template/player.js      行為（字幕引擎/歷史 library.json 對接/專注觀看）
供稿原檔保真拆解，去個人化版見 player-latest-depersonalized.html。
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

_TEMPLATE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "player_template")
_cache: dict[str, str] = {}


def _load(name: str) -> str:
    if name not in _cache:
        with open(os.path.join(_TEMPLATE_DIR, name), encoding="utf-8") as f:
            _cache[name] = f.read()
    return _cache[name]


def assemble_template() -> str:
    """build：骨架 + body + css + boot + player.js 組回單檔模板。"""
    return (_load("template.html")
            .replace("__BODY_HTML__", _load("body.html"))
            .replace("__PLAYER_CSS__", _load("player.css"))
            .replace("__BOOT_JS__", _load("boot.js"))
            .replace("__PLAYER_JS__", _load("player.js")))


def __getattr__(name: str):  # TEMPLATE 相容舊引用（tests/player_variants）
    if name == "TEMPLATE":
        return assemble_template()
    raise AttributeError(name)


def _icon_data_uri() -> str:
    import base64
    here = os.path.dirname(os.path.abspath(__file__))
    for cand in (os.path.join(here, "..", "icon", "hustle-orange-128.png"),
                 os.path.join(here, "icon", "hustle-orange-128.png")):
        if os.path.exists(cand):
            with open(cand, "rb") as f:
                return "data:image/png;base64," + base64.b64encode(f.read()).decode()
    return "data:,"


def _example_archive(video_id: str, title: str, data: list[dict]) -> list[dict]:
    """無歷史庫時的範例列（供稿三槽位，去個人化）。"""
    return [
        {"id": "example-template-demo", "title": title, "date": "2026-01-03",
         "videoId": video_id, "url": "https://youtu.be/" + video_id,
         "subUrl": "", "segments": data},
        {"id": "example-history-a", "title": "範例歷史作品 A（歷史槽位 A）",
         "date": "2026-01-02", "videoId": "VIDEO_ID",
         "url": "https://youtu.be/VIDEO_ID", "subUrl": "",
         "segments": [
             {"start": 0.0, "end": 3.0, "kind": "dialog",
              "text": "【歷史字幕 A】這波視野先搶下來，巴龍團我們先開！"},
             {"start": 3.0, "end": 6.2, "kind": "dialog",
              "text": "【歷史字幕 A】對面閃現都交了，直接往後排追擊！"},
             {"start": 6.2, "end": 9.5, "kind": "dialog",
              "text": "【歷史字幕 A】漂亮！中路一波推平，辛苦啦大家！"}]},
        {"id": "example-history-b", "title": "範例歷史作品 B（歷史槽位 B）",
         "date": "2026-01-01", "videoId": "VIDEO_ID",
         "url": "https://youtu.be/VIDEO_ID", "subUrl": "",
         "segments": [
             {"start": 0.0, "end": 3.2, "kind": "dialog",
              "text": "【歷史字幕 B】早安！今天準備出發前往比賽場館。"},
             {"start": 3.2, "end": 6.5, "kind": "dialog",
              "text": "【歷史字幕 B】點擊右上角「原片 YouTube」就會直接連到這部作品對應網址。"},
             {"start": 6.5, "end": 10.0, "kind": "dialog",
              "text": "【歷史字幕 B】也可以點上方「＋ 載入字幕」直接匯入本機 .srt / .vtt 檔！"}]},
    ]


def write_player(segments: list[Segment], texts: list[str],
                 video_id: str, title: str, path: str,
                 shift: float = -0.5, allow_blank: bool = False,
                 check: str = "full", history: list[dict] | None = None):
    """產單檔播放頁。history 為 library.json items（可選）：注入為
    歷史列初始值，載入時 JS 再 fetch library.json 即時對接。"""
    if check == "count":
        if len(texts) != len(segments):
            raise ValueError(
                f"段數不符：譯文 {len(texts)} 段，段落 {len(segments)} 段")
    else:
        validate_alignment(segments, texts, allow_blank=allow_blank)
    data = [{"start": round(max(0.0, s.start + shift), 2),
             "end": round(max(0.0, s.end + shift), 2),
             "kind": getattr(s, "kind", "dialog"), "text": t}
            for s, t in zip(segments, texts) if t.strip()]
    if history:
        here = os.path.basename(path)
        archive = [{
            "id": it.get("path", ""), "title": it.get("title", ""),
            "date": it.get("date", ""), "videoId": it.get("video_id", ""),
            "url": "https://youtu.be/" + str(it.get("video_id", "")),
            "subUrl": "", "path": it.get("path", ""),
            "segCount": it.get("segments"),
            "segments": data if it.get("path") == here else None,
        } for it in history if it.get("video_id") and it.get("path")]
        if not any(a["path"] == here for a in archive):
            archive.insert(0, {"id": here, "title": title, "date": "",
                               "videoId": video_id,
                               "url": "https://youtu.be/" + video_id,
                               "subUrl": "", "path": here,
                               "segCount": len(data), "segments": data})
    else:
        archive = _example_archive(video_id, title, data)
    dump = lambda v: json.dumps(v, ensure_ascii=False).replace("</", "<\\/")
    page = (assemble_template()
            .replace("__TITLE__", html.escape(title))
            .replace("__PLAYER_FILE__", os.path.basename(path))
            .replace("__ICON__", _icon_data_uri())
            .replace("__VIDEO_ID_JSON__", dump(video_id))
            .replace("__SEGMENTS_JSON__", dump(data))
            .replace("__ARCHIVE_JSON__", dump(archive))
            .replace("__VIDEO_ID__", video_id)
            .replace("__SEG_COUNT__", str(len(data))))
    with open(path, "w", encoding="utf-8") as f:
        f.write(page)
    return len(data)


def _main() -> int:
    ap = argparse.ArgumentParser(description="趕橘 Hustle Orange：產生播放頁（解耦模板 build 單檔）")
    ap.add_argument("--segments")
    ap.add_argument("--texts")
    ap.add_argument("--ko-srt")
    ap.add_argument("--zh-srt")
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
        args.allow_blank, check = True, "count"
    elif args.segments and args.texts:
        check = "full"
        from pipeline import load_segments
        segments = load_segments(args.segments)
        with open(args.texts, encoding="utf-8") as f:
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
