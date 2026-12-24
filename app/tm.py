"""翻譯記憶（TM）：翻過的韓文段落存起來，下次同句直接沿用。

記憶庫預設 ``work/tm.json``（個人翻譯資料，不進封包；``--tm`` 可改
路徑）。每條：正規化韓文為鍵（去空白與標點差異），值含韓文原文、
繁中譯文、來源影片、次數、日期。檔案不存在或壞掉一律回空庫，
不崩管線。

套用分兩級：完全命中（正規化後相同）直接填譯文，agent 不用翻；
高相似（difflib ratio >= FUZZY_THRESHOLD，門檻 E4 工程歸納未校準）
附參考譯文，agent 參考改寫。verify 通過的成品自動入庫，
同頻道影片越翻越快。
"""
from __future__ import annotations

import datetime
import difflib
import json
import os
import unicodedata

FILENAME = "tm.json"
DEFAULT_PATH = os.path.join("work", FILENAME)
FUZZY_THRESHOLD = 0.85  # E4：工程歸納，未以真實新片校準
MIN_KEY_LEN = 2


def normalize(text: str) -> str:
    """Key form: drop whitespace/punctuation/symbols, lowercase.
    OCR spacing and punctuation jitter then still exact-match."""
    out = []
    for ch in (text or "").strip().lower():
        if ch.isspace():
            continue
        if unicodedata.category(ch)[0] in ("P", "S"):
            continue
        out.append(ch)
    return "".join(out)


def load(path: str = DEFAULT_PATH) -> dict:
    """{normalized_key: entry}; missing/corrupt/wrong-shape -> {}."""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    entries = data.get("entries") if isinstance(data, dict) else None
    if not isinstance(entries, dict):
        return {}
    return {k: v for k, v in entries.items()
            if isinstance(v, dict) and v.get("ko") and v.get("zh")}


def save(path: str, entries: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"version": 1, "entries": entries}, f,
                  ensure_ascii=False, indent=1, sort_keys=True)
    os.replace(tmp, path)


def add_pairs(pairs, source: str = "", path: str = DEFAULT_PATH,
              date: str | None = None) -> dict:
    """Ingest (ko, zh) pairs. Skips blanks and sub-MIN_KEY_LEN noise.
    Same key re-ingested: newest translation wins (user correction),
    count grows. Returns {added, updated, skipped, total}."""
    entries = load(path)
    added = updated = skipped = 0
    today = date or datetime.date.today().isoformat()
    for ko, zh in pairs:
        ko, zh = (ko or "").strip(), (zh or "").strip()
        key = normalize(ko)
        if not zh or len(key) < MIN_KEY_LEN:
            skipped += 1
            continue
        if key in entries:
            e = entries[key]
            e["ko"], e["zh"] = ko, zh
            e["count"] = int(e.get("count", 1)) + 1
            e["date"] = today
            if source:
                e["source"] = source
            updated += 1
        else:
            entries[key] = {"ko": ko, "zh": zh, "source": source,
                            "count": 1, "date": today}
            added += 1
    if added or updated:
        save(path, entries)
    return {"added": added, "updated": updated, "skipped": skipped,
            "total": len(entries)}


def lookup(text: str, entries: dict | None = None,
           path: str = DEFAULT_PATH,
           threshold: float = FUZZY_THRESHOLD) -> dict | None:
    """Exact hit -> {kind:'exact', zh, score:1.0, ko, source};
    else best fuzzy >= threshold -> {kind:'fuzzy', ...}; else None."""
    entries = load(path) if entries is None else entries
    key = normalize(text)
    if len(key) < MIN_KEY_LEN or not entries:
        return None
    hit = entries.get(key)
    if hit:
        return {"kind": "exact", "zh": hit["zh"], "ko": hit["ko"],
                "score": 1.0, "source": hit.get("source", "")}
    best, best_score = None, 0.0
    for cand_key, e in entries.items():
        # length prefilter: ratio can't reach threshold beyond this
        if abs(len(cand_key) - len(key)) > max(2, len(key) * 0.35):
            continue
        score = difflib.SequenceMatcher(None, key, cand_key).ratio()
        if score > best_score:
            best, best_score = e, score
    if best is not None and best_score >= threshold:
        return {"kind": "fuzzy", "zh": best["zh"], "ko": best["ko"],
                "score": round(best_score, 3),
                "source": best.get("source", "")}
    return None


def apply_segments(segments, path: str = DEFAULT_PATH,
                   threshold: float = FUZZY_THRESHOLD) -> tuple[list, dict]:
    """Per-segment TM result list (None where no hit) + hit stats."""
    entries = load(path)
    results, exact, fuzzy = [], 0, 0
    for s in segments:
        r = lookup(s.text, entries=entries, threshold=threshold)
        results.append(r)
        if r and r["kind"] == "exact":
            exact += 1
        elif r:
            fuzzy += 1
    return results, {"tm_entries": len(entries), "tm_exact": exact,
                     "tm_fuzzy": fuzzy,
                     "tm_hit": exact + fuzzy,
                     "tm_total": len(segments)}


def search(term: str, path: str = DEFAULT_PATH) -> list[dict]:
    term = term.strip()
    return [e for e in load(path).values()
            if term in e["ko"] or term in e["zh"]]


def stats(path: str = DEFAULT_PATH) -> dict:
    entries = load(path)
    sources: dict[str, int] = {}
    for e in entries.values():
        src = e.get("source") or "(unknown)"
        sources[src] = sources.get(src, 0) + 1
    return {"path": os.path.abspath(path), "entries": len(entries),
            "sources": sources,
            "total_uses": sum(int(e.get("count", 1))
                              for e in entries.values())}
