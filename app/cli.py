"""趕橘 Hustle Orange (subtitle-ocr) single CLI entry point.

Subcommands (every step of the workflow lives here; agents run these
instead of hand-typing brew/venv/ffmpeg/http.server commands):
  doctor    check python/.venv/ffmpeg/OCR packages, say what to fix
  setup     auto-fix the environment (.venv, pip, imageio-ffmpeg fallback)
  download  YouTube link -> 480p/30fps video-only file (fallback chain:
            innertube -> yt-dlp if installed -> headless browser)
  calibrate one frame + strip-box overlay for a new channel
  ocr       video -> subtitle segments.json (strip frames + local OCR)
  srt       segments.json -> SRT/ASS (Korean, or translated with --texts)
  glossary  list/search/apply the name & term tables
  mount     segments/SRT + optional translation -> Tampermonkey .user.js
  player    segments/SRT + translation -> standalone player page HTML
  library   list/add/remove player history (library.json next to player)
  tm        list/search/stats/ingest translation memory (work/tm.json)
  serve     serve the player page on localhost (avoids YouTube error 153)
  oneclick  YouTube link -> Korean .user.js + SRT, fully automatic;
            Chinese version too when <id>.zh.txt already exists
  verify    alignment + segment count + userscript/player checks

Interface language: --lang zh|en|vi (default zh; before or after
the subcommand, --help follows it too).

Every subcommand supports --json (single JSON object on stdout, progress
on stderr) for agents like Antigravity to parse. Exit 0 on success,
non-zero with a clear message on failure.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calibrate as calibrate_mod  # noqa: E402
import doctor as doctor_mod  # noqa: E402
import glossary as glossary_mod  # noqa: E402
import library as library_mod  # noqa: E402
import serve as serve_mod  # noqa: E402
import tm as tm_mod  # noqa: E402
from core import Segment, write_ass, write_srt  # noqa: E402
from download import DownloadError, download, download_with_report  # noqa: E402
from from_srt import parse_srt  # noqa: E402
from mount import AlignmentError, validate_alignment, write_userscript  # noqa: E402
from i18n import LANGS, normalize, t  # noqa: E402
from pipeline import load_segments, run, save_segments  # noqa: E402

VERSION = "2.1"


def emit(args, result: dict, human: str):
    if getattr(args, "json", False):
        print(json.dumps({"ok": True, **result}, ensure_ascii=False))
    else:
        print(human)


def fail(args, message: str, code: int = 1, extra: dict | None = None):
    if getattr(args, "json", False):
        print(json.dumps({"ok": False, "error": message, **(extra or {})},
                         ensure_ascii=False))
    print(t(getattr(args, "lang", "zh"), "error_prefix", msg=message),
          file=sys.stderr)
    sys.exit(code)


def progress_fn(args):
    if getattr(args, "json", False):
        return lambda msg: print(msg, file=sys.stderr, flush=True)
    return lambda msg: print(msg, flush=True)


def video_id_from_url(url: str, lang: str = "zh") -> str:
    m = re.search(r"(?:youtu\.be/|youtube\.com/(?:watch\?v=|shorts/|live/))"
                  r"([A-Za-z0-9_-]{6,})", url)
    if not m:
        raise ValueError(t(lang, "bad_video_id", url=url))
    return m.group(1)


def strips_arg(args):
    """Parse --strips or fail clearly. None means pipeline defaults."""
    if not getattr(args, "strips", None):
        return None
    try:
        return calibrate_mod.parse_strips(args.strips, args.lang)
    except ValueError as e:
        fail(args, str(e), 2)


def install_steps(lang: str) -> str:
    return t(lang, "install_steps")


# ---------------------------------------------------------------- download
def _download_or_fail(args, url, out, height, section=None):
    """Run the download fallback chain; on failure exit with the
    per-method attempts in --json. Returns the report dict."""
    try:
        return download_with_report(
            url, out, height=height, section=section,
            no_check_certificates=args.no_check_certificates)
    except DownloadError as e:
        fail(args, t(args.lang, "download_failed", e=e),
             extra={"attempts": e.attempts})
    except Exception as e:
        fail(args, t(args.lang, "download_failed", e=e))


def cmd_download(args):
    report = _download_or_fail(args, args.url, args.out, args.height,
                               section=args.section)
    path = report["path"]
    size = os.path.getsize(path)
    emit(args, {"command": "download", "path": os.path.abspath(path),
                "bytes": size, "height_cap": args.height, "fps_cap": 30,
                "method": report["method"],
                "attempts": report["attempts"]},
         t(args.lang, "downloaded_msg", path=path,
           mb=f"{size/1e6:.1f}", height=args.height,
           method=report["method"]))


# --------------------------------------------------------------------- ocr
def cmd_ocr(args):
    if not os.path.exists(args.video):
        fail(args, t(args.lang, "video_missing", path=args.video), 2)
    stats: dict = {}
    try:
        segments = run(args.video, args.out + "-frames", fps=args.fps,
                       start=args.start, duration=args.duration,
                       workers=args.workers, trigger=not args.no_trigger,
                       stats=stats, strips=strips_arg(args),
                       progress=progress_fn(args), lang=args.lang)
    except Exception as e:
        fail(args, t(args.lang, "ocr_failed", e=e))
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    save_segments(segments, args.out + ".segments.json")
    gstats = glossary_mod.write_todo(
        segments, args.out + ".todo.txt",
        os.path.basename(args.out) + ".zh.txt", lang=args.lang,
        tm_path=args.tm, draft_path=args.out + ".zh.draft.txt")
    emit(args, {"command": "ocr",
                "segments_json": os.path.abspath(args.out + ".segments.json"),
                "segments": len(segments), **gstats, **stats},
         t(args.lang, "ocr_done_msg", out=args.out, n=len(segments),
           calls=stats["ocr_calls"], frames=stats["total_frames"],
           skip=f"{stats['skip_ratio']:.0%}", workers=stats["workers"],
           extract=f"{stats['extract_sec']:.1f}",
           ocr=f"{stats['ocr_sec']:.1f}",
           total=f"{stats['total_sec']:.1f}"))


# --------------------------------------------------------------------- srt
def cmd_srt(args):
    try:
        segments = load_segments(args.segments)
    except Exception as e:
        fail(args, t(args.lang, "segments_unreadable", e=e), 2)
    texts = None
    if args.texts:
        with open(args.texts, encoding="utf-8") as f:
            texts = f.read().splitlines()
        try:
            validate_alignment(segments, texts, allow_blank=args.allow_blank,
                               lang=args.lang)
        except AlignmentError as e:
            fail(args, t(args.lang, "align_failed_no_output", e=e), 2)
    outputs = []
    if args.format in ("srt", "both"):
        write_srt(segments, args.out, texts)
        outputs.append(args.out)
    if args.format in ("ass", "both"):
        ass_out = (re.sub(r"\.srt$", ".ass", args.out)
                   if args.format == "both" else args.out)
        write_ass(segments, ass_out, texts)
        outputs.append(ass_out)
    emit(args, {"command": "srt", "path": os.path.abspath(outputs[0]),
                "outputs": [os.path.abspath(o) for o in outputs],
                "segments": len(segments),
                "translated": texts is not None},
         t(args.lang, "srt_done_msg", paths=", ".join(outputs),
           n=len(segments)))


# ------------------------------------------------------------------- mount
def _segments_and_texts(args):
    """Resolve mount inputs to (segments, texts|None)."""
    if args.ko_srt:
        with open(args.ko_srt, encoding="utf-8-sig") as f:
            ko = parse_srt(f.read())
        if not ko:
            fail(args, t(args.lang, "ko_srt_empty", path=args.ko_srt), 2)
        segments = [Segment(start=k[0], end=k[1], text=k[2]) for k in ko]
        if args.zh_srt:
            with open(args.zh_srt, encoding="utf-8-sig") as f:
                zh = parse_srt(f.read())
            if len(zh) != len(ko):
                diff = len(zh) - len(ko)
                fail(args, t(args.lang, "srt_count_mismatch_mount",
                             zh=len(zh), ko=len(ko), diff=abs(diff),
                             dir=t(args.lang,
                                   "more" if diff > 0 else "less")), 2)
            drift = max((abs(z[0] - k[0]) for z, k in zip(zh, ko)),
                        default=0.0)
            return segments, [z[2] for z in zh], drift
        return segments, None, 0.0
    if args.segments:
        segments = load_segments(args.segments)
        if args.texts:
            with open(args.texts, encoding="utf-8") as f:
                texts = f.read().splitlines()
            try:
                validate_alignment(segments, texts,
                                   allow_blank=args.allow_blank,
                                   lang=args.lang)
            except AlignmentError as e:
                fail(args, t(args.lang, "align_failed_no_script", e=e), 2)
            return segments, texts, 0.0
        return segments, None, 0.0
    fail(args, t(args.lang, "mount_needs"), 2)


def cmd_mount(args):
    segments, texts, drift = _segments_and_texts(args)
    lang = "zh" if texts is not None else "ko"
    write_userscript(segments, texts or [s.text for s in segments],
                     args.video_id, args.title or args.video_id, args.out,
                     shift=args.shift, update_url=args.update_url,
                     allow_blank=True)
    base = re.sub(r"\.user\.js$", "", args.out)
    write_srt(segments, base + ".srt", texts)
    outputs = [args.out, base + ".srt"]
    if texts is not None:
        write_ass(segments, base + ".ass", texts)
        outputs.append(base + ".ass")
    emit(args, {"command": "mount", "lang": lang,
                "outputs": [os.path.abspath(p) for p in outputs],
                "segments": len(segments), "timestamp_drift_sec": drift},
         t(args.lang, "mounted_msg", sub_lang=lang,
           paths=", ".join(outputs), n=len(segments))
         + "\n" + install_steps(args.lang))


# ---------------------------------------------------------------- oneclick
def cmd_oneclick(args):
    try:
        vid = video_id_from_url(args.url, args.lang)
    except ValueError as e:
        fail(args, str(e), 2)
    os.makedirs(args.outdir, exist_ok=True)
    prefix = os.path.join(args.outdir, vid)
    video = args.video
    downloaded = None
    if not video:
        report = _download_or_fail(args, args.url, prefix + ".mp4",
                                   args.height)
        video = report["path"]
        downloaded = {"path": os.path.abspath(video),
                      "bytes": os.path.getsize(video),
                      "method": report["method"],
                      "attempts": report["attempts"]}
        progress_fn(args)(f"downloaded: {video} "
                          f"({downloaded['bytes']/1e6:.1f} MB, "
                          f"method={report['method']})")
    stats: dict = {}
    try:
        segments = run(video, prefix + "-frames", duration=args.duration,
                       workers=args.workers, stats=stats,
                       strips=strips_arg(args), progress=progress_fn(args),
                       lang=args.lang)
    except Exception as e:
        fail(args, t(args.lang, "ocr_failed", e=e))
    save_segments(segments, prefix + ".segments.json")
    write_srt(segments, prefix + ".ko.srt")
    write_userscript(segments, [s.text for s in segments], vid, vid,
                     prefix + ".ko.user.js", allow_blank=True)
    outputs = [prefix + ".ko.user.js", prefix + ".ko.srt",
               prefix + ".segments.json"]
    human = [t(args.lang, "oneclick_ko_done",
               js=prefix + ".ko.user.js", srt=prefix + ".ko.srt",
               n=len(segments), calls=stats["ocr_calls"],
               frames=stats["total_frames"],
               skip=f"{stats['skip_ratio']:.0%}")]
    zh_path = prefix + ".zh.txt"
    gstats: dict = {}
    if os.path.exists(zh_path):
        with open(zh_path, encoding="utf-8") as f:
            texts = f.read().splitlines()
        try:
            validate_alignment(segments, texts, lang=args.lang)
        except AlignmentError as e:
            fail(args, t(args.lang, "zh_align_failed", e=e), 2)
        write_userscript(segments, texts, vid, vid, prefix + ".zh.user.js")
        write_srt(segments, prefix + ".zh.srt", texts)
        write_ass(segments, prefix + ".zh.ass", texts)
        outputs += [prefix + ".zh.user.js", prefix + ".zh.srt",
                    prefix + ".zh.ass"]
        human.append(t(args.lang, "zh_done", path=prefix + ".zh.user.js"))
    else:
        todo = prefix + ".todo.txt"
        gstats = glossary_mod.write_todo(
            segments, todo, os.path.basename(zh_path), lang=args.lang,
            tm_path=args.tm,
            draft_path=prefix + ".zh.draft.txt")
        outputs.append(todo)
        human.append(t(args.lang, "todo_pending", path=todo))
        human.append(t(args.lang, "todo_glossary",
                       n=gstats["glossary_applied"],
                       lines=gstats["glossary_lines"]))
    human.append(install_steps(args.lang))
    human.append(t(args.lang, "script_path",
                   path=os.path.abspath(prefix + ".ko.user.js")))
    emit(args, {"command": "oneclick", "video_id": vid,
                "downloaded": downloaded, "segments": len(segments),
                "outputs": [os.path.abspath(p) for p in outputs],
                **gstats, **stats},
         "\n".join(human))


# ------------------------------------------------------------------ verify

def _check_leftover(args, texts, checks, problems):
    left = glossary_mod.leftover_proper(texts)
    checks["glossary_leftover"] = left
    if left:
        problems.append(t(args.lang, "verify_leftover_proper",
                          terms=", ".join(
                              f"{x['source']}→{x['target']}×{x['count']}"
                              for x in left[:10])))

def cmd_verify(args):
    checks: dict = {}
    problems: list[str] = []
    tm_pairs: list[tuple[str, str]] = []
    if args.segments and args.texts:
        segments = load_segments(args.segments)
        with open(args.texts, encoding="utf-8") as f:
            texts = f.read().splitlines()
        checks["segments"] = len(segments)
        checks["text_lines"] = len(texts)
        try:
            validate_alignment(segments, texts, allow_blank=args.allow_blank,
                               lang=args.lang)
            checks["alignment"] = "ok"
        except AlignmentError as e:
            checks["alignment"] = "fail"
            problems.append(str(e))
        _check_leftover(args, texts, checks, problems)
        tm_pairs = [(seg.text, txt) for seg, txt in zip(segments, texts)]
    if args.ko_srt:
        with open(args.ko_srt, encoding="utf-8-sig") as f:
            ko = parse_srt(f.read())
        checks["ko_segments"] = len(ko)
        if args.zh_srt:
            with open(args.zh_srt, encoding="utf-8-sig") as f:
                zh = parse_srt(f.read())
            checks["zh_segments"] = len(zh)
            if len(zh) != len(ko):
                problems.append(t(args.lang, "verify_count_mismatch",
                              zh=len(zh), ko=len(ko)))
            else:
                checks["segment_count"] = "ok"
                checks["timestamp_drift_sec"] = max(
                    (abs(z[0] - k[0]) for z, k in zip(zh, ko)), default=0.0)
            _check_leftover(args, [z[2] for z in zh], checks, problems)
            if len(zh) == len(ko):
                tm_pairs = [(k[2], z[2]) for k, z in zip(ko, zh)]
    if args.script:
        with open(args.script, encoding="utf-8") as f:
            src = f.read()
        checks["script_bytes"] = len(src.encode())
        checks["metadata"] = ("==UserScript==" in src
                              and "@match" in src)
        if not checks["metadata"]:
            problems.append(t(args.lang, "verify_no_metadata"))
        node = subprocess.run(["node", "--check", args.script],
                              capture_output=True, text=True)
        if node.returncode == 0:
            checks["syntax"] = "ok (node --check)"
        elif "No such file" in (node.stderr or ""):
            checks["syntax"] = "skipped (node not found)"
        else:
            checks["syntax"] = "fail"
            problems.append(t(args.lang, "verify_syntax_error",
                              e=node.stderr.strip()[:300]))
        m = re.search(r"const SEGMENTS = (\[.*?\]);", src, re.S)
        if m:
            try:
                checks["script_segments"] = len(json.loads(m.group(1)))
            except json.JSONDecodeError:
                problems.append(t(args.lang, "verify_segments_not_json"))
    if args.player:
        with open(args.player, encoding="utf-8") as f:
            page = f.read()
        checks["player_bytes"] = len(page.encode())
        checks["player_local_guide"] = "localGuide" in page
        if not checks["player_local_guide"]:
            problems.append(t(args.lang, "verify_no_local_guide"))
        m = re.search(r"const SEGMENTS = (\[.*?\]);", page, re.S)
        if m:
            try:
                checks["player_segments"] = len(json.loads(m.group(1)))
            except json.JSONDecodeError:
                problems.append(t(args.lang, "verify_player_segments_not_json"))
        else:
            problems.append(t(args.lang, "verify_player_no_segments"))
        if "VIDEO_ID" in page:
            checks["player_video_id"] = t(args.lang, "verify_player_placeholder")
    if not checks:
        fail(args, t(args.lang, "verify_needs"), 2)
    if problems:
        if args.json:
            print(json.dumps({"ok": False, "command": "verify",
                              "checks": checks, "problems": problems},
                             ensure_ascii=False))
        for p in problems:
            print(t(args.lang, "problem_prefix", msg=p), file=sys.stderr)
        sys.exit(1)
    if tm_pairs and not args.no_tm:
        try:  # verified pairs grow the translation memory
            checks["tm_ingest"] = tm_mod.add_pairs(
                tm_pairs, source=args.video_id or "", path=args.tm)
        except OSError:
            pass  # TM must never fail a passing verify
    emit(args, {"command": "verify", "checks": checks},
         "verify ok: " + ", ".join(f"{k}={v}" for k, v in checks.items()))


# ------------------------------------------------------------------ doctor
def cmd_doctor(args):
    checks = doctor_mod.check(args.root, args.lang)
    missing = [c["name"] for c in checks
               if not c["ok"] and not c.get("optional")]
    if missing:
        if args.json:
            print(json.dumps({"ok": False, "command": "doctor",
                              "checks": checks, "missing": missing},
                             ensure_ascii=False))
        for c in checks:
            mark = "ok " if c["ok"] else t(args.lang, "missing_mark")
            print(f"[{mark}] {c['name']}: {c['detail']}"
                  + ("" if c["ok"] else f" → {c['fix']}"), file=sys.stderr)
        sys.exit(1)
    emit(args, {"command": "doctor", "checks": checks, "missing": []},
         "doctor ok: " + ", ".join(
             f"{c['name']}={c['detail']}" for c in checks))


def cmd_setup(args):
    try:
        result = doctor_mod.setup(args.root, dry_run=args.dry_run,
                                  progress=progress_fn(args),
                                  lang=args.lang)
    except Exception as e:
        fail(args, t(args.lang, "setup_failed", e=e))
    if not result["ok"] and not args.dry_run:
        if args.json:
            print(json.dumps({"ok": False, "command": "setup", **result},
                             ensure_ascii=False))
        missing = [c["name"] for c in result["checks"] if not c["ok"]]
        print(t(args.lang, "setup_still_missing",
                names=", ".join(missing)), file=sys.stderr)
        sys.exit(1)
    emit(args, {"command": "setup", **result},
         t(args.lang, "setup_done",
           actions=("；" if args.lang == "zh" else "; ")
           .join(result["actions"])
           or t(args.lang, "setup_nothing")))


# --------------------------------------------------------------- calibrate
def cmd_calibrate(args):
    video = args.video
    if video.startswith(("http://", "https://")):
        os.makedirs(args.out, exist_ok=True)
        try:
            vid = video_id_from_url(video, args.lang)
        except ValueError as e:
            fail(args, str(e), 2)
        dest = os.path.join(args.out, vid + ".mp4")
        if not os.path.exists(dest):
            try:
                download(video, dest, height=args.height)
            except Exception as e:
                fail(args, t(args.lang, "download_failed", e=e))
        video = dest
    try:
        result = calibrate_mod.calibrate(video, at=args.at, outdir=args.out,
                                         strips=strips_arg(args),
                                         lang=args.lang)
    except Exception as e:
        fail(args, t(args.lang, "calibrate_failed", e=e), 2)
    emit(args, {"command": "calibrate", **result},
         t(args.lang, "calibrate_done", overlay=result["overlay"],
           frame=result["frame"], at=args.at, hint=result["hint"]))


# ---------------------------------------------------------------- glossary
def cmd_glossary(args):
    if args.action == "list":
        tables = glossary_mod.list_tables(lang=args.lang)
        emit(args, {"command": "glossary", "action": "list",
                    "tables": tables,
                    "total": sum(t["entries"] for t in tables)},
             "\n".join(t(args.lang, "glossary_entries", file=tb["file"],
                         desc=tb["description"], n=tb["entries"])
                       for tb in tables))
    elif args.action == "search":
        hits = glossary_mod.search(args.term)
        emit(args, {"command": "glossary", "action": "search",
                    "term": args.term, "hits": hits},
             "\n".join(f"{h['source']} → {h['target']}（{h['table']}）"
                       for h in hits)
             or t(args.lang, "glossary_no_hits", term=args.term))
    elif args.action == "apply":
        with open(args.infile, encoding="utf-8-sig") as f:
            text = f.read()
        fixed, n = glossary_mod.apply_text(text)
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(fixed)
        emit(args, {"command": "glossary", "action": "apply",
                    "path": os.path.abspath(args.out), "replacements": n},
             t(args.lang, "glossary_applied", path=args.out, n=n))
    else:
        fail(args, t(args.lang, "glossary_needs"), 2)


# ------------------------------------------------------------------ player
def cmd_player(args):
    from player_v2 import write_player
    if args.ko_srt and args.zh_srt:
        with open(args.ko_srt, encoding="utf-8-sig") as f:
            ko = parse_srt(f.read())
        with open(args.zh_srt, encoding="utf-8-sig") as f:
            zh = parse_srt(f.read())
        if len(zh) != len(ko):
            fail(args, t(args.lang, "player_count_mismatch",
                         zh=len(zh), ko=len(ko)), 2)
        segments = [Segment(start=k[0], end=k[1], text=k[2]) for k in ko]
        texts = [z[2] for z in zh]
        check = "count"
    elif args.segments and args.texts:
        segments = load_segments(args.segments)
        with open(args.texts, encoding="utf-8") as f:
            texts = f.read().split("\n")
        check = "full"
    else:
        fail(args, t(args.lang, "player_needs"), 2)
    try:
        history = library_mod.load(library_mod.library_path_for(args.out))
        n = write_player(segments, texts, args.video_id,
                         args.title or args.video_id, args.out,
                         allow_blank=True, check=check, history=history or None)
    except Exception as e:
        fail(args, t(args.lang, "player_failed", e=e), 2)
    result = {"command": "player", "path": os.path.abspath(args.out),
              "segments": n}
    try:  # history layer: register into library.json beside the player
        entry = library_mod.add(
            library_mod.library_path_for(args.out), args.video_id,
            args.title or args.video_id, n, args.out)
        result["library"] = entry
    except OSError:
        pass  # history must never block delivering the player page
    if args.serve:
        # Chain straight into serve: agent delivers a localhost link,
        # user never double-clicks into error 153.
        def ready(url):
            emit(args, {**result, "url": url, "serving": True},
                 t(args.lang, "player_done_serve", n=n, path=args.out,
                   url=url))
            sys.stdout.flush()
        try:
            serve_mod.serve(args.out, port=args.port,
                            open_browser=args.open, on_ready=ready,
                            lang=args.lang)
        except Exception as e:
            fail(args, t(args.lang, "serve_failed", e=e))
        return
    emit(args, result,
         t(args.lang, "player_done", n=n, path=args.out))


# ----------------------------------------------------------------- library
def cmd_library(args):
    path = args.library or os.path.join("work", library_mod.FILENAME)
    if args.action == "list":
        items = library_mod.load(path)
        human = "\n".join(
            f"{it.get('date','')}  {it.get('title','')}  "
            f"({it.get('segments','?')} 段)  {it.get('path','')}"
            for it in items) or t(args.lang, "library_empty")
        emit(args, {"command": "library", "action": "list",
                    "path": os.path.abspath(path), "items": items}, human)
    elif args.action == "add":
        if not args.video_id or not args.player:
            fail(args, t(args.lang, "library_add_needs"), 2)
        lib = args.library or library_mod.library_path_for(args.player)
        entry = library_mod.add(lib, args.video_id,
                                args.title or args.video_id,
                                args.segments or 0, args.player)
        emit(args, {"command": "library", "action": "add",
                    "path": os.path.abspath(lib), "entry": entry},
             t(args.lang, "library_added", title=entry["title"]))
    elif args.action == "remove":
        if not args.key:
            fail(args, t(args.lang, "library_remove_needs"), 2)
        ok = library_mod.remove(path, args.key)
        emit(args, {"command": "library", "action": "remove",
                    "path": os.path.abspath(path), "removed": ok},
             t(args.lang, "library_removed" if ok else "library_not_found",
               key=args.key))


# ---------------------------------------------------------------------- tm
def cmd_tm(args):
    if args.action == "list":
        entries = sorted(tm_mod.load(args.tm).values(),
                         key=lambda e: e.get("date", ""), reverse=True)
        human = "\n".join(
            f"{e.get('date','')}  {e['ko']} → {e['zh']}"
            f"  ({e.get('source','')}, ×{e.get('count',1)})"
            for e in entries[:50]) or t(args.lang, "tm_empty")
        emit(args, {"command": "tm", "action": "list",
                    "path": os.path.abspath(args.tm),
                    "entries": entries}, human)
    elif args.action == "search":
        hits = tm_mod.search(args.term or "", path=args.tm)
        emit(args, {"command": "tm", "action": "search",
                    "term": args.term, "hits": hits},
             "\n".join(f"{h['ko']} → {h['zh']}" for h in hits)
             or t(args.lang, "glossary_no_hits", term=args.term))
    elif args.action == "stats":
        st = tm_mod.stats(args.tm)
        emit(args, {"command": "tm", "action": "stats", **st},
             t(args.lang, "tm_stats_msg", entries=st["entries"],
               sources=", ".join(f"{k}:{v}"
                                 for k, v in st["sources"].items())
               or "-", uses=st["total_uses"]))
    elif args.action == "ingest":
        if args.segments and args.texts:
            segments = load_segments(args.segments)
            with open(args.texts, encoding="utf-8") as f:
                texts = f.read().splitlines()
            pairs = [(seg.text, txt)
                     for seg, txt in zip(segments, texts)]
        elif args.ko_srt and args.zh_srt:
            with open(args.ko_srt, encoding="utf-8-sig") as f:
                ko = parse_srt(f.read())
            with open(args.zh_srt, encoding="utf-8-sig") as f:
                zh = parse_srt(f.read())
            if len(zh) != len(ko):
                fail(args, t(args.lang, "verify_count_mismatch",
                             zh=len(zh), ko=len(ko)), 2)
            pairs = [(k[2], z[2]) for k, z in zip(ko, zh)]
        else:
            fail(args, t(args.lang, "tm_ingest_needs"), 2)
        result = tm_mod.add_pairs(pairs, source=args.source or "",
                                  path=args.tm)
        emit(args, {"command": "tm", "action": "ingest", **result},
             t(args.lang, "tm_ingested_msg", **result))


# ------------------------------------------------------------------- serve
def cmd_serve(args):
    def ready(url):
        emit(args, {"command": "serve", "url": url,
                    "path": os.path.abspath(args.file), "serving": True},
             t(args.lang, "serve_ready", url=url))
        sys.stdout.flush()
    try:
        serve_mod.serve(args.file, port=args.port,
                        open_browser=args.open, on_ready=ready,
                        lang=args.lang)
    except FileNotFoundError as e:
        fail(args, str(e), 2)
    except OSError as e:
        fail(args, t(args.lang, "serve_failed", e=e))



def build_parser(lang: str = "zh") -> argparse.ArgumentParser:
    lang = normalize(lang)
    ap = argparse.ArgumentParser(
        prog="subtitle-ocr", description=t(lang, "prog_desc"))
    ap.add_argument("--lang", choices=LANGS, default=None,
                    help=t(lang, "lang_help"))
    ap.add_argument("--version", action="version",
                    version=f"趕橘 Hustle Orange {VERSION}")
    sub = ap.add_subparsers(dest="command", required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true",
                        help=t(lang, "json_help"))
    # SUPPRESS default: a --lang before the subcommand must survive
    common.add_argument("--lang", choices=LANGS,
                        default=argparse.SUPPRESS,
                        help=t(lang, "lang_help"))

    p = sub.add_parser("download", parents=[common],
                       help=t(lang, "help_download"))
    p.add_argument("url")
    p.add_argument("out")
    p.add_argument("--height", type=int, default=480)
    p.add_argument("--section", default=None, help=t(lang, "help_section"))
    p.add_argument("--no-check-certificates", action="store_true",
                   help=t(lang, "help_no_check_cert"))
    p.set_defaults(fn=cmd_download)

    p = sub.add_parser("ocr", parents=[common], help=t(lang, "help_ocr"))
    p.add_argument("video")
    p.add_argument("--out", default="work/out", help=t(lang, "help_out_prefix"))
    p.add_argument("--fps", type=float, default=2.0)
    p.add_argument("--start", type=float, default=0.0)
    p.add_argument("--duration", type=float, default=None)
    p.add_argument("--workers", type=int, default=None,
                   help=t(lang, "help_workers"))
    p.add_argument("--no-trigger", action="store_true",
                   help=t(lang, "help_no_trigger"))
    p.add_argument("--strips", default=None, help=t(lang, "help_strips"))
    p.add_argument("--tm", default=tm_mod.DEFAULT_PATH,
                   help=t(lang, "help_tm_path"))
    p.set_defaults(fn=cmd_ocr)

    p = sub.add_parser("srt", parents=[common], help=t(lang, "help_srt"))
    p.add_argument("--segments", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--texts", default=None, help=t(lang, "help_texts"))
    p.add_argument("--format", choices=["srt", "ass", "both"],
                   default="srt", help=t(lang, "help_format"))
    p.add_argument("--allow-blank", action="store_true")
    p.set_defaults(fn=cmd_srt)

    p = sub.add_parser("mount", parents=[common], help=t(lang, "help_mount"))
    p.add_argument("--segments", default=None)
    p.add_argument("--texts", default=None, help=t(lang, "help_texts"))
    p.add_argument("--ko-srt", default=None, help=t(lang, "help_ko_srt"))
    p.add_argument("--zh-srt", default=None, help=t(lang, "help_zh_srt"))
    p.add_argument("--video-id", required=True)
    p.add_argument("--out", required=True, help=t(lang, "help_out_userjs"))
    p.add_argument("--title", default=None)
    p.add_argument("--shift", type=float, default=-0.5,
                   help=t(lang, "help_shift"))
    p.add_argument("--update-url", default=None,
                   help=t(lang, "help_update_url"))
    p.add_argument("--allow-blank", action="store_true")
    p.set_defaults(fn=cmd_mount)

    p = sub.add_parser("oneclick", parents=[common],
                       help=t(lang, "help_oneclick"))
    p.add_argument("url")
    p.add_argument("--outdir", default="work/oneclick")
    p.add_argument("--height", type=int, default=480)
    p.add_argument("--workers", type=int, default=None)
    p.add_argument("--video", default=None, help=t(lang, "help_video_local"))
    p.add_argument("--duration", type=float, default=None,
                   help=t(lang, "help_duration_test"))
    p.add_argument("--no-check-certificates", action="store_true",
                   help=t(lang, "help_no_check_cert"))
    p.add_argument("--strips", default=None, help=t(lang, "help_strips"))
    p.add_argument("--tm", default=tm_mod.DEFAULT_PATH,
                   help=t(lang, "help_tm_path"))
    p.set_defaults(fn=cmd_oneclick)

    p = sub.add_parser("verify", parents=[common],
                       help=t(lang, "help_verify"))
    p.add_argument("--segments", default=None)
    p.add_argument("--texts", default=None)
    p.add_argument("--ko-srt", default=None)
    p.add_argument("--zh-srt", default=None)
    p.add_argument("--script", default=None, help=t(lang, "help_script_path"))
    p.add_argument("--player", default=None)
    p.add_argument("--allow-blank", action="store_true")
    p.add_argument("--tm", default=tm_mod.DEFAULT_PATH,
                   help=t(lang, "help_tm_path"))
    p.add_argument("--no-tm", action="store_true", help=t(lang, "help_no_tm"))
    p.add_argument("--video-id", default=None, help=t(lang, "help_tm_source"))
    p.set_defaults(fn=cmd_verify)

    p = sub.add_parser("doctor", parents=[common],
                       help=t(lang, "help_doctor"))
    p.add_argument("--root", default=doctor_mod.PROJECT_ROOT,
                   help=t(lang, "help_root"))
    p.set_defaults(fn=cmd_doctor)

    p = sub.add_parser("setup", parents=[common], help=t(lang, "help_setup"))
    p.add_argument("--root", default=doctor_mod.PROJECT_ROOT)
    p.add_argument("--dry-run", action="store_true",
                   help=t(lang, "help_dry_run"))
    p.set_defaults(fn=cmd_setup)

    p = sub.add_parser("calibrate", parents=[common],
                       help=t(lang, "help_calibrate"))
    p.add_argument("video", help=t(lang, "help_calibrate_video"))
    p.add_argument("--at", type=float, default=60.0, help=t(lang, "help_at"))
    p.add_argument("--out", default="work/calibrate",
                   help=t(lang, "help_out_dir"))
    p.add_argument("--height", type=int, default=480,
                   help=t(lang, "help_height_dl"))
    p.add_argument("--strips", default=None,
                   help=t(lang, "help_strips_draw"))
    p.set_defaults(fn=cmd_calibrate)

    p = sub.add_parser("glossary", parents=[common],
                       help=t(lang, "help_glossary"))
    p.add_argument("action", choices=["list", "search", "apply"])
    p.add_argument("term", nargs="?", default=None, help=t(lang, "help_term"))
    p.add_argument("--in", dest="infile", default=None,
                   help=t(lang, "help_in_file"))
    p.add_argument("--out", default=None, help=t(lang, "help_out_file"))
    p.set_defaults(fn=cmd_glossary)

    p = sub.add_parser("player", parents=[common],
                       help=t(lang, "help_player"))
    p.add_argument("--segments", default=None)
    p.add_argument("--texts", default=None, help=t(lang, "help_texts"))
    p.add_argument("--ko-srt", default=None)
    p.add_argument("--zh-srt", default=None)
    p.add_argument("--video-id", required=True)
    p.add_argument("--title", default=None)
    p.add_argument("--out", required=True, help=t(lang, "help_out_html"))
    p.add_argument("--serve", action="store_true",
                   help=t(lang, "help_serve_flag"))
    p.add_argument("--port", type=int, default=8000)
    p.add_argument("--open", action="store_true", help=t(lang, "help_open_flag"))
    p.set_defaults(fn=cmd_player)

    p = sub.add_parser("library", parents=[common],
                       help=t(lang, "help_library"))
    p.add_argument("action", choices=["list", "add", "remove"])
    p.add_argument("key", nargs="?", default=None,
                   help=t(lang, "help_library_key"))
    p.add_argument("--library", default=None,
                   help=t(lang, "help_library_path"))
    p.add_argument("--video-id", default=None)
    p.add_argument("--title", default=None)
    p.add_argument("--segments", type=int, default=None)
    p.add_argument("--player", default=None, help=t(lang, "help_out_html"))
    p.set_defaults(fn=cmd_library)

    p = sub.add_parser("tm", parents=[common], help=t(lang, "help_tm"))
    p.add_argument("action", choices=["list", "search", "stats", "ingest"])
    p.add_argument("term", nargs="?", default=None, help=t(lang, "help_term"))
    p.add_argument("--tm", default=tm_mod.DEFAULT_PATH,
                   help=t(lang, "help_tm_path"))
    p.add_argument("--segments", default=None)
    p.add_argument("--texts", default=None, help=t(lang, "help_texts"))
    p.add_argument("--ko-srt", default=None)
    p.add_argument("--zh-srt", default=None)
    p.add_argument("--source", default=None, help=t(lang, "help_tm_source"))
    p.set_defaults(fn=cmd_tm)

    p = sub.add_parser("serve", parents=[common], help=t(lang, "help_serve"))
    p.add_argument("file", help=t(lang, "help_serve_file"))
    p.add_argument("--port", type=int, default=8000, help=t(lang, "help_port"))
    p.add_argument("--open", action="store_true", help=t(lang, "help_open_flag"))
    p.set_defaults(fn=cmd_serve)
    return ap


def _prescan_lang(argv) -> str:
    """Find --lang anywhere so --help itself prints in that language.
    Invalid values fall back to zh here; argparse choices reject them."""
    argv = list(argv)
    for i, a in enumerate(argv):
        if a == "--lang" and i + 1 < len(argv):
            return normalize(argv[i + 1])
        if a.startswith("--lang="):
            return normalize(a.split("=", 1)[1])
    return "zh"


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    lang = _prescan_lang(argv)
    args = build_parser(lang).parse_args(argv)
    args.lang = normalize(getattr(args, "lang", None) or lang)
    args.fn(args)


if __name__ == "__main__":
    main()
