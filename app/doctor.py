"""Environment check + auto-setup, so agents run one CLI command instead
of hand-running brew/winget/venv/pip steps from the docs.

``cli.py doctor`` reports every requirement (python, .venv, ffmpeg,
OCR packages) with a fix hint, plus the two optional download fallbacks
(yt-dlp, system Chrome/Chromium for the headless-browser fallback):
those are reported as ``optional`` and never block the mainline or
setup. ``cli.py setup`` fixes what it can automatically: create .venv,
pip install -r requirements.txt (+certifi), and when no system ffmpeg
exists, install imageio-ffmpeg and link its bundled binary into
.venv/bin/ffmpeg (the no-Homebrew workaround). What it cannot fix (no
Python at all, no network) it says plainly. Setup never installs the
optional fallbacks.

Stdlib only: doctor/setup must work under the system python3 before
.venv exists, so nothing here imports the heavy OCR stack.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

from download import find_browser, find_ytdlp
from i18n import t

# import name -> pip package name (requirements.txt is the install source)
PACKAGES = {
    "rapidocr": "rapidocr",
    "onnxruntime": "onnxruntime",
    "PIL": "pillow",
    "numpy": "numpy",
}

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def venv_python(root: str) -> str:
    if os.name == "nt":
        return os.path.join(root, ".venv", "Scripts", "python.exe")
    return os.path.join(root, ".venv", "bin", "python")


def venv_bin(root: str, name: str) -> str:
    sub = "Scripts" if os.name == "nt" else "bin"
    exe = name + ".exe" if os.name == "nt" else name
    return os.path.join(root, ".venv", sub, exe)


def _run(cmd: list[str]) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return p.returncode, (p.stdout + p.stderr).strip()
    except Exception as e:  # missing binary, timeout, ...
        return 1, str(e)


def check(root: str = PROJECT_ROOT, lang: str = "zh") -> list[dict]:
    """Return [{name, ok, detail, fix}] for every requirement."""
    checks: list[dict] = []

    ver = sys.version_info
    checks.append({
        "name": "python",
        "ok": ver >= (3, 11),
        "detail": f"{ver.major}.{ver.minor}.{ver.micro} ({sys.executable})",
        "fix": t(lang, "fix_python"),
    })

    vpy = venv_python(root)
    venv_ok = os.path.isfile(vpy)
    checks.append({
        "name": "venv",
        "ok": venv_ok,
        "detail": vpy if venv_ok else t(lang, "venv_missing"),
        "fix": t(lang, "fix_venv"),
    })

    ffmpeg = shutil.which("ffmpeg") or (
        venv_bin(root, "ffmpeg") if os.path.isfile(venv_bin(root, "ffmpeg"))
        else None)
    ff_detail = t(lang, "ffmpeg_missing")
    if ffmpeg:
        rc, out = _run([ffmpeg, "-version"])
        ff_detail = out.splitlines()[0] if rc == 0 and out else ffmpeg
    checks.append({
        "name": "ffmpeg",
        "ok": bool(ffmpeg),
        "detail": ff_detail,
        "fix": t(lang, "fix_ffmpeg"),
    })


    for mod, pkg in PACKAGES.items():
        if not venv_ok:
            checks.append({"name": f"package:{pkg}", "ok": False,
                           "detail": t(lang, "pkg_not_yet"),
                           "fix": t(lang, "fix_setup")})
            continue
        rc, _ = _run([vpy, "-c", f"import {mod}"])
        checks.append({
            "name": f"package:{pkg}",
            "ok": rc == 0,
            "detail": t(lang, "pkg_installed") if rc == 0 else t(lang, "pkg_missing"),
            "fix": t(lang, "fix_pkg"),
        })

    # Optional download fallbacks: reported, never blocking. ok stays
    # True so missing fallbacks cannot fail doctor/setup; "available"
    # carries the real state.
    ytdlp = find_ytdlp()
    checks.append({
        "name": "fallback:yt-dlp",
        "ok": True,
        "optional": True,
        "available": bool(ytdlp),
        "detail": (t(lang, "ytdlp_found", path=" ".join(ytdlp))
                   if ytdlp else t(lang, "ytdlp_missing_optional")),
        "fix": t(lang, "fix_ytdlp_optional"),
    })
    browser = find_browser()
    checks.append({
        "name": "fallback:browser",
        "ok": True,
        "optional": True,
        "available": bool(browser),
        "detail": (t(lang, "browser_found", path=browser)
                   if browser else t(lang, "browser_missing_optional")),
        "fix": t(lang, "fix_browser_optional"),
    })
    return checks


def setup_plan(root: str = PROJECT_ROOT, lang: str = "zh") -> list[str]:
    """Human/agent-readable list of what setup would do right now."""
    plan = []
    checks = {c["name"]: c for c in check(root, lang)}
    if not checks["venv"]["ok"]:
        plan.append(t(lang, "plan_venv"))
    if any(not c["ok"] for n, c in checks.items()
           if n.startswith("package:")):
        plan.append("pip install -r requirements.txt certifi")
    if not checks["ffmpeg"]["ok"]:
        plan.append(t(lang, "plan_ffmpeg"))
    return plan


def setup(root: str = PROJECT_ROOT, dry_run: bool = False,
          progress=lambda msg: print(msg, flush=True),
          lang: str = "zh") -> dict:
    """Fix the environment. Returns {actions, checks, ok}."""
    if sys.version_info < (3, 11):
        raise RuntimeError(t(lang, "python_too_old",
                             ver=f"{sys.version_info.major}."
                                 f"{sys.version_info.minor}"))
    plan = setup_plan(root, lang)
    if dry_run:
        return {"actions": [f"(dry-run) {p}" for p in plan],
                "checks": check(root, lang), "ok": not plan}
    actions: list[str] = []
    vpy = venv_python(root)
    if not os.path.isfile(vpy):
        progress(t(lang, "prog_venv"))
        subprocess.run([sys.executable, "-m", "venv",
                        os.path.join(root, ".venv")], check=True)
        actions.append(t(lang, "plan_venv"))
    req = os.path.join(root, "requirements.txt")
    progress("pip install -r requirements.txt certifi …")
    subprocess.run([vpy, "-m", "pip", "install", "-r", req, "certifi"],
                   check=True)
    actions.append("pip install -r requirements.txt certifi")

    if not (shutil.which("ffmpeg")
            or os.path.isfile(venv_bin(root, "ffmpeg"))):
        progress(t(lang, "prog_ffmpeg_fallback"))
        subprocess.run([vpy, "-m", "pip", "install", "imageio-ffmpeg"],
                       check=True)
        rc, out = _run([vpy, "-c",
                        "import imageio_ffmpeg;"
                        "print(imageio_ffmpeg.get_ffmpeg_exe())"])
        src = out.strip().splitlines()[-1] if rc == 0 and out else ""
        if not src or not os.path.isfile(src):
            raise RuntimeError(t(lang, "ffmpeg_binary_missing"))
        dst = venv_bin(root, "ffmpeg")
        if os.path.lexists(dst):
            os.remove(dst)
        try:
            os.symlink(src, dst)
        except OSError:
            shutil.copy2(src, dst)
        actions.append(t(lang, "action_ffmpeg_linked"))

    checks = check(root, lang)
    return {"actions": actions, "checks": checks,
            "ok": all(c["ok"] for c in checks if not c.get("optional"))}
