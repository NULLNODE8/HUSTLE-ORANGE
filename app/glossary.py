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


# --- automatic proper-noun pre-apply (agent never hand-looks-up) ----------
# Only proper nouns are auto-applied to the to-translate file: heroes,
# player nicknames, player real names, plus a small allowlist of team /
# event names that live in the everyday table. The everyday table itself
# is NOT auto-applied: single-syllable sources (비=雨, 합=配合, 등=背)
# substring-mangle ordinary Korean (실비, 합류, 등장). Sources shorter
# than 2 syllables (진=燼 inside 진짜) and known everyday collisions
# (브랜드=brand vs Brand) are excluded for the same reason; the agent
# still sees the original line next to the pre-applied one.
PROPER_TABLES = {TABLES[0][0], TABLES[1][0], TABLES[2][0]}
PROPER_ALLOWLIST = {"한화생명", "월즈"}
PROPER_EXCLUDE = {"브랜드", "실비"}  # brand/insurance collisions


def proper_entries(glossary_dir: str = GLOSSARY_DIR) -> list[dict]:
    return [e for e in load(glossary_dir)
            if len(e["source"]) >= 2
            and e["source"] not in PROPER_EXCLUDE
            and (e["table"] in PROPER_TABLES
                 or e["source"] in PROPER_ALLOWLIST)]


def apply_proper(text: str,
                 entries: list[dict] | None = None) -> tuple[str, int]:
    """Pre-apply proper nouns only. Returns (new_text, count)."""
    return apply_text(text, entries if entries is not None
                      else proper_entries())


def leftover_proper(texts: list[str],
                    entries: list[dict] | None = None) -> list[dict]:
    """Proper-noun sources still present in translated texts (verify)."""
    entries = entries if entries is not None else proper_entries()
    joined = "\n".join(texts)
    return [{"source": e["source"], "target": e["target"],
             "count": joined.count(e["source"])}
            for e in entries if e["source"] in joined]


def write_todo(segments, path: str, zh_name: str,
               lang: str = "zh", tm_path: str | None = None,
               draft_path: str | None = None) -> dict:
    """Write the to-translate file with proper nouns already applied.

    Each line: index, time range, pre-applied text; when pre-apply
    changed the line, the Korean original follows after ' || ' so the
    agent can sanity-check without opening the glossary.

    Translation memory (tm.py) is consulted first: exact hits are
    filled in and marked [TM] (agent copies, does not retranslate),
    fuzzy hits append a [TM~87%] reference translation. When
    draft_path is given, a .zh.draft.txt is written with exact hits
    prefilled and the rest blank, ready for the agent to complete
    into zh_name. Returns stats {todo, glossary_applied,
    glossary_lines, tm_exact, tm_fuzzy, tm_hit, tm_total, tm_entries,
    draft?}."""
    import tm as tm_mod  # local: tm has no glossary dependency
    tm_results, tm_stats = tm_mod.apply_segments(
        segments, path=tm_path or tm_mod.DEFAULT_PATH)
    entries = proper_entries()
    applied = changed = 0
    draft_lines = []
    with open(path, "w", encoding="utf-8") as f:
        f.write(t(lang, "todo_header", name=zh_name))
        f.write(t(lang, "tm_header", hit=tm_stats["tm_hit"],
                  total=tm_stats["tm_total"],
                  exact=tm_stats["tm_exact"],
                  fuzzy=tm_stats["tm_fuzzy"]))
        for i, s in enumerate(segments):
            hit = tm_results[i]
            if hit and hit["kind"] == "exact":
                f.write(f"{i}\t{s.start:.1f}-{s.end:.1f}\t"
                        f"[TM] {hit['zh']} || {s.text}\n")
                draft_lines.append(hit["zh"])
                continue
            draft_lines.append("")
            fixed, n = apply_proper(s.text, entries)
            applied += n
            line = f"{i}\t{s.start:.1f}-{s.end:.1f}\t{fixed}"
            if n:
                changed += 1
                line += f" || {s.text}"
            if hit:  # fuzzy reference
                line += (f" || [TM~{hit['score']:.0%}] {hit['zh']}"
                         f"（{hit['ko']}）")
            f.write(line + "\n")
    out = {"todo": os.path.abspath(path),
           "glossary_applied": applied, "glossary_lines": changed,
           **tm_stats}
    if draft_path:
        with open(draft_path, "w", encoding="utf-8") as f:
            f.write("\n".join(draft_lines) + "\n")
        out["draft"] = os.path.abspath(draft_path)
    return out
