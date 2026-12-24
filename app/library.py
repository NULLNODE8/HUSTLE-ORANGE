"""趕橘歷史庫：之前做好的播放頁登記在 library.json，播放器歷史面板讀它。

library.json 放在播放頁同一個目錄（serve 同目錄可讀，歷史面板
fetch('library.json') 相對路徑）。每筆：video_id、title、date、
segments、path（同目錄相對檔名）、thumb（YouTube 縮圖 URL）。
檔案不存在或壞掉一律回空清單，不崩頁、不擋產播放頁。
"""
from __future__ import annotations

import datetime
import json
import os

FILENAME = "library.json"


def thumb_url(video_id: str) -> str:
    return f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"


def load(path: str) -> list[dict]:
    """Read entries; missing/corrupt/wrong-shape -> []."""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return []
    items = data.get("items") if isinstance(data, dict) else data
    if not isinstance(items, list):
        return []
    out = []
    for it in items:
        if isinstance(it, dict) and it.get("video_id") and it.get("path"):
            out.append(it)
    return out


def save(path: str, items: list[dict]) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"version": 1, "items": items}, f,
                  ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def add(path: str, video_id: str, title: str, segments: int,
        player_path: str, date: str | None = None) -> dict:
    """Register (or refresh) one entry; newest first, dedupe by path."""
    rel = os.path.basename(player_path)
    entry = {
        "video_id": video_id,
        "title": title or video_id,
        "date": date or datetime.date.today().isoformat(),
        "segments": int(segments),
        "path": rel,
        "thumb": thumb_url(video_id),
    }
    items = [it for it in load(path) if it.get("path") != rel]
    items.insert(0, entry)
    save(path, items)
    return entry


def remove(path: str, key: str) -> bool:
    """Remove by video_id or path; True if something was removed."""
    items = load(path)
    kept = [it for it in items
            if it.get("video_id") != key and it.get("path") != key]
    if len(kept) == len(items):
        return False
    save(path, kept)
    return True


def library_path_for(player_path: str) -> str:
    return os.path.join(os.path.dirname(os.path.abspath(player_path)),
                        FILENAME)
