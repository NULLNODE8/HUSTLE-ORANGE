<p align="center"><a href="README.md">繁體中文</a> | <strong>English</strong> | <a href="README.vi.md">Tiếng Việt</a></p>

<p align="center">
  <img src="icon/hustle-orange-128.png" width="128" alt="趕橘 Hustle Orange">
</p>

<h1 align="center">趕橘 Hustle Orange</h1>

<p align="center"><strong>v2.1</strong> (2026-12-24)</p>

<p align="center">
  <strong>Out before the subtitles.</strong><br>
  Reads the Korean subtitles burned into a YouTube video, translates them into Traditional Chinese, and mounts them back onto the player.
</p>

<p align="center">
  <img src="github-intro.en.webp" width="960" alt="Hustle Orange intro animation: send a YouTube URL, it reads the burned-in Korean subtitles, translates and aligns them, and mounts them back onto the player">
</p>

---

> **v2.1**: the downloader is now a self-written Innertube module (stdlib only) as the mainline, with no third-party downloader dependency; if the mainline fails it walks a fallback chain (see "Download fallback chain" below). Everything else matches v1.
> Wired into the VERI white-model registry (candidate; see `veri-manifest.json` and `veri-canvas.html`; player references `fx:subtitle-editorial-player`).

When official subtitles aren't up yet and only auto-CC exists, the Korean subtitles burned into the picture are actually the original text the editor wrote — reading those is more accurate than reading auto-recognition.

Hustle Orange runs a video offline, once: download → extract frames and crop the subtitle bands → local Korean OCR → merge into timed segments → translate → produce a Tampermonkey script or a custom player page. **No Live capture, no uploading the video, no waiting for official subtitles.**

**New here? Start with [開始這裡.en.md](開始這裡.en.md)** — three paths, just pick one.

## 🆕 First-time install: follow these steps in order

Never installed it? No problem — walk through these six steps first:

1. **Download**: open https://github.com/NULLNODE8/HUSTLE-ORANGE and click the green **Code** button → **Download ZIP**.
2. **Unzip**: extract the ZIP into a folder (e.g. `hustle-orange`); don't open files inside the archive.
3. **Open the right app**: on **Mac**, open **Gemini** (it can bind a folder); on **Windows**, open **Antigravity IDE** (https://antigravity.google/download — pick the IDE edition). ⚠️ **On Windows do not use the Gemini app — it has no folder-based task mode and cannot run this.**
4. **Open the folder and paste the task brief**: Open Folder, select the extracted folder, type "start", or paste the whole [ANTIGRAVITY-任務書.en.md](ANTIGRAVITY-任務書.en.md), then send it your YouTube URL.
5. **Lots of approval prompts the first time is normal**: the first run installs Python, builds the environment, and downloads the OCR model, asking for approval at each step — glance at it, and allow project-local installs. The first run is the painful one; afterwards everything is cached and you just paste a URL.
6. **Motion is off by default on Windows**: the player starts with motion effects off on Windows (anti-jitter) — not a bug. Click the **Motion on/off** toolbar button to enable it; your choice is saved. Mac defaults to on.

## Windows: use Antigravity IDE, not the Gemini app

> ⚠️ **Gemini on Windows has no folder-based Task mode — it cannot be used for this.** The Windows Gemini app cannot open a project folder or run the CLI; on Windows open Antigravity IDE instead (first choice) or Muse.

Be clear on this first: **the Windows Gemini app has no folder binding, cannot run the CLI, and pasting the task brief there does nothing — do not use it.** The Mac Gemini app can bind a folder, so on Mac keep using Gemini as before.

- The Windows route: download the **Antigravity IDE** build from https://antigravity.google/download (pick the IDE, not the chat-only app) and sign in with the same Google account — same quota. The free plan already has Task mode; paying only changes quota and models, so no need to pay first.
- Alternative if you do not want Antigravity IDE: open **Muse** instead (download the Windows build from https://claude.ai/download), open the Hustle Orange folder and paste [MUSE-任務書.en.md](MUSE-任務書.en.md); Antigravity IDE stays the first choice (Task mode is in the free plan).
- Or use **ChatGPT (Codex)**: download the ChatGPT desktop app from https://chatgpt.com/download (Windows via Microsoft Store), sign in, pick **Codex** in the sidebar, open the Hustle Orange folder (Local mode), and paste [CHATGPT-任務書.en.md](CHATGPT-任務書.en.md); regular ChatGPT chat cannot open folders — do not use it. Free-plan quota follows OpenAI's terms (not measured here).
- Open the project: **File → Open Folder**, pick the unzipped Hustle Orange folder, type "Start", or paste the whole [ANTIGRAVITY-任務書.en.md](ANTIGRAVITY-任務書.en.md).
- Folder not recognized (the agent says it cannot find the workspace): open PowerShell inside the Hustle Orange folder, run `git init`, restart Antigravity IDE, and Open Folder again; if that still fails, turn on **Agent → Non-Workspace File Access** in settings. No Git yet? Install Git for Windows first (git-scm.com, Next all the way).
- Too many consent dialogs: switch settings to auto-approve / sandbox mode so running the CLI does not ask every time; it still asks for big things like deleting files or network access.
- Getting / updating the files: just downloading — open https://github.com/NULLNODE8/HUSTLE-ORANGE , click the green **Code** button → **Download ZIP**, unzip and use it. Staying in sync — paste `git clone https://github.com/NULLNODE8/HUSTLE-ORANGE.git` in PowerShell; after that, updates are just `git pull` inside the folder. Pushing your own update: `git add .`, `git commit -m "update"`, `git push`; the first push pops open a browser to sign in to GitHub — once is enough.

### 🔕 Note: player motion is off by default on Windows (anti-jitter)

> **On Windows the player page starts with motion effects off — on purpose, not a bug.** The subtitle line-change animation could jitter repeatedly on Windows, so motion defaults to off there for a steady picture. To turn it on, click the **Motion on/off** button in the player toolbar; your choice is saved in the browser (IndexedDB preference) and remembered across reloads and browser restarts. **Mac defaults to on** — nothing to change. The jitter itself is fixed: the line-change animation plays only once when the main segment actually switches, and a still screen runs zero animations.

## Two ways to use it

### I just want to watch with subtitles (viewer)

You don't run any program. The creator gives you a `.user.js` file:

1. Install the [Tampermonkey](https://www.tampermonkey.net/) extension in Chrome
2. Open `chrome://extensions` → Tampermonkey "Details" → turn on "**Allow user scripts**" (without this step the script looks enabled but does nothing — this is the easiest place to get stuck)
3. Drag the `.user.js` into the Chrome window; on the install page that pops up, click "Install"
4. Open the video, refresh, press play — the Chinese subtitles appear, and pause/seek stay in sync automatically

Don't want to install an extension? You can also open the **player page** the creator gives you: a single-file HTML page, with Chinese shown in a subtitle bar below the video and a transcript you can click to jump to a line. Don't just double-click the file to open it (file:// gets blocked by YouTube, error 153) — hand the file to your AI and tell it to run `cli.py serve` to start a local server and give you a link; the player page also detects this itself and pops up a guide card.

### I want to make subtitles (creator)

**Easiest: let an AI run it.** First switch Gemini / Antigravity to Task mode (the one that can run commands and read/write files; regular chat / quick mode only replies with text and cannot run the CLI). Open this folder in Antigravity (or a similar tool), type "開始" (start), and send it the YouTube URL (if you don't, it will ask; it repeats the title back to confirm before running). It reads the task brief itself, checks the environment, fills in missing tools, runs the pipeline, and translates. You just send the URL, answer by picking options, and click Allow.

**Run it yourself:**

```bash
# Requirement: Python 3.11+ (the CLI fills in the rest)
python3 app/cli.py setup --json     # creates .venv, installs packages, fills in ffmpeg
python3 app/cli.py doctor --json    # re-checks the environment

# Paste a link, one click produces the Korean script + SRT
.venv/bin/python app/cli.py oneclick https://youtu.be/VIDEO_ID --json
```

The OCR model (about 13 MB) downloads automatically on the first run; after that it runs offline. For Windows commands, see the [detailed guide](詳細說明.en.md) (untested).

## Translating into Chinese

`oneclick` produces the Korean version first; for Chinese, pick one of three paths:

| Path | How |
|---|---|
| **A. Gemini translates the SRT** (smoothest) | Paste the `.todo.txt` from oneclick to Gemini (proper nouns already applied from the glossary — no lookup), keep numbering and timestamps, translate only the remaining Korean. Import the result with `cli.py mount --ko-srt --zh-srt` to produce the Chinese script — if the segment counts don't match, it stops and tells you by how many |
| **B. Translation file** | Write the translation one segment per line into `.zh.txt` and re-run oneclick; the alignment check blocks overall misalignment |
| **C. Mac local translation** | `mac/` SubTranslate (Apple Translation), untested |

The glossary lives in `glossary/` (767 entries): champion names, LCK player nicknames and real names, everyday Korean terms. The CLI pre-applies proper nouns when writing `.todo.txt`, so translation needs no per-term lookup; `verify` checks for leftovers. `GEMINI.md` at the project root auto-loads the rules and frequent-term table into Gemini.

Translation memory lives in `work/tm.json`: verified Korean→Chinese segment pairs are ingested automatically; the next `.todo.txt` prefills exact hits marked `[TM]` (no retranslation, `.zh.draft.txt` comes prefilled) and attaches `[TM~%]` reference translations for similar lines. Hit stats are in the file header; manage it with `cli.py tm list|search|stats|ingest`.

## How it works

```
YouTube link
  → the built-in downloader fetches 480p video-only (samples only 2fps; no audio or 60fps needed)
  → ffmpeg extracts one frame every 0.5 seconds, crops two subtitle bands (dialogue band / [bracketed notes] band)
  → local Korean OCR (RapidOCR PP-OCRv5, recognition only, no detection; unchanged frames are skipped)
  → identical text merges into time segments (multi-frame voting washes out misreads)
  → translation (guarded by the alignment check)
  → Tampermonkey script / SRT / ASS / player page
```

Measured (first 180 seconds of a sample video, ordinary desktop CPU): total time about 177 seconds, OCR trigger skipped 34% of frames; segment text similarity between 480p and 720p was 0.92 — switch to 720p for channels with small subtitles.

Automated tests: 46 passing; glossary: 767 entries.

Download speed comparison (2026-12-24, same 25-minute video, ≤480p/30fps video-only, same network): round 1 median was 82 s on both sides (v1 0.93 MB/s, v2 1.02 MB/s); round 2 ran 5 randomized interleaved runs each, failures recorded as-is:

| Round 2 | Success | Median time | Mean time | Median speed |
|---|---|---|---|---|
| v1 yt-dlp (76.0 MB AV1) | 3/5 | 51.3 s | 47.6 s | 1.48 MB/s |
| v2 self-written (83.5 MB VP9) | 3/5 | 46.8 s | 46.0 s | 1.79 MB/s |

Same success rate, speed gap within network variance — no winner; failures were mostly intermittent YouTube 403s. v2 therefore adds a fallback chain (primary → yt-dlp → headless browser) to turn single-method success into chain success.

Download fallback chain (the mainline occasionally gets stream HTTP 403 — 3 of 5 measured runs succeeded — hence the fallbacks): 1) self-written Innertube mainline → 2) yt-dlp (only if already installed on the machine; called as an external tool, never imported, never auto-installed, not in requirements; same format conditions: ≤480p, fps≤30 preferred, video-only, mp4) → 3) headless browser + ffmpeg (opens the YouTube page, intercepts the googlevideo stream URLs the player itself requests, downloads and remuxes to mp4; the engine is the system Chromium/Chrome, the control layer is a self-written CDP client — no Playwright/Puppeteer dependency; unavailable if no browser is installed). `doctor` reports whether each fallback is present; missing fallbacks never block the mainline. On success the `--json` `method` field says which method worked; on total failure the error and `attempts` give each method's reason.

Every step lives in a single CLI (`doctor` / `setup` / `calibrate` / `download` / `ocr` / `srt` / `glossary` / `mount` / `player` / `serve` / `oneclick` / `verify` / `tm` / `library`), each supporting `--json`, exit 0 on success, and a clear reason on failure. The only manual steps are installing Tampermonkey (a browser action) and the translation itself.

## Project structure

```
app/          pipeline and CLI (download, OCR, merging, mounting, player-page generator)
mac/          native Mac version (Vision OCR + Apple Translation, untested)
glossary/     glossary (champions, players, everyday terms)
skill/        skill pack for AI operation
icon/         running-orange icon (theme color #E89341 sampled from the icon)
*-任務書.md   complete task briefs to paste into Gemini / Grok / Muse
*-教學.html   illustrated tutorials (open in a browser)
github-intro.html        intro animation (single file, plays when opened in a browser)
github-intro.webp        intro animation WebP (the one at the top of the GitHub readme)
github-intro-scenes.json intro animation copy source (edit copy here)
index.html   sample player page (placeholder video + sample subtitles, for viewing the interface; use cli.py player for a real video)
```

## History library

Every player page built with `cli.py player` is registered automatically in `library.json` beside the player (video, title, date, segment count, thumbnail). The "歷史作品" (History) shelf at the top of the player lists finished ones; tap one to switch, and the current one is marked. Subtitles imported in the browser and player settings (display mode, font, subtitle shade, text size, focus view) persist in the browser's IndexedDB across reloads and restarts. Manage manually with `cli.py library list|add|remove`. A missing or corrupt history file just shows an empty state and never breaks playback.

## Known limitations

- Subtitle band positions are tuned to the sample channel's burned-in subtitles; a different channel needs the bands recalibrated
- Korean spacing occasionally sticks together and speaker names are occasionally misread; multi-frame voting and translation correction handle it
- Translation is not fully automatic: Chinese goes through one of the three paths above
- Live streams don't work — wait until the video is up and downloadable; the upside is accurate timestamps and re-runnable runs
- The Windows Gemini app has no folder binding (tested 2026-12-24); on Windows use Antigravity IDE instead. The IDE route and the native Mac version are not yet fully tested


## License

MIT License — see [LICENSE](LICENSE). Use, modify, redistribute, and use commercially, as long as the copyright notice is kept.
