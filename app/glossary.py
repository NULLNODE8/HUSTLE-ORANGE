"""Glossary lookup/apply as CLI steps (was: agent hand-reads four CSVs).

``cli.py glossary list``     — the four tables + entry counts
``cli.py glossary search 詞`` — entries whose source/target contains 詞
``cli.py glossary apply --in translated.srt --out fixed.srt``
    — replace leftover Korean terms with glossary targets (longest
      source first, so 崔玄準 (Doran) wins over shorter overlaps)

Translation itself stays with the agent/model; this closes the
lookup-and-fix loop around it without opening CSVs by hand.
"""
from __future__ import annotations

import csv
import os

from i18n import t

GLOSSARY_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "glossary")

TABLES = [
    ("英雄聯盟_glossary.csv", "英雄韓文名 → 中文名"),
    ("LCK選手 韓轉英_glossary.csv", "選手暱稱韓文 → 英文 ID"),
    ("LCK選手韓文轉中文_glossary.csv", "選手本名韓文 → 中文名(ID)"),
    ("韓國用語_glossary.csv", "韓國日常用語 → 中文"),
]


def load(glossary_dir: str = GLOSSARY_DIR) -> list[dict]:
    """All entries: [{table, source, target}]. Missing files are skipped
    here; list_tables() reports them so doctor-style checks can see."""
    entries = []
    for fname, _desc in TABLES:
        path = os.path.join(glossary_dir, fname)
        if not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                src = (row.get("source") or "").strip()
                tgt = (row.get("target") or "").strip()
                if src and tgt:
                    entries.append({"table": fname, "source": src,
                                    "target": tgt})
    return entries


def list_tables(glossary_dir: str = GLOSSARY_DIR,
                lang: str = "zh") -> list[dict]:
    out = []
    entries = load(glossary_dir)
    for i, (fname, desc) in enumerate(TABLES):
        out.append({
            "file": fname,
            "description": t(lang, f"glossary_desc_{i}"),
            "exists": os.path.isfile(os.path.join(glossary_dir, fname)),
            "entries": sum(1 for e in entries if e["table"] == fname),
        })
    return out


def search(term: str, glossary_dir: str = GLOSSARY_DIR) -> list[dict]:
    term = term.strip()
    return [e for e in load(glossary_dir)
            if term in e["source"] or term in e["target"]]


def apply_text(text: str, entries: list[dict] | None = None) -> tuple[str, int]:
    """Replace glossary sources with targets, longest source first.
    Returns (new_text, replacement_count)."""
    entries = entries if entries is not None else load()
    count = 0
    for e in sorted(entries, key=lambda e: -len(e["source"])):
        n = text.count(e["source"])
        if n:
            text = text.replace(e["source"], e["target"])
            count += n
    return text, count
