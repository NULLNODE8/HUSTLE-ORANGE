<p align="center">[繁體中文](README.md) | **English** | [Tiếng Việt](README.vi.md)</p>

<p align="center">
  <img src="icon/hustle-orange-128.png" width="128" alt="趕橘 Hustle Orange">
</p>

<h1 align="center">趕橘 Hustle Orange</h1>

<p align="center">
  <strong>Out before the subtitles.</strong><br>
  Reads the Korean subtitles burned into a YouTube video, translates them into Traditional Chinese, and mounts them back onto the player.
</p>

<p align="center">
  <img src="github-intro.en.webp" width="960" alt="Hustle Orange intro animation: send a YouTube URL, it reads the burned-in Korean subtitles, translates and aligns them, and mounts them back onto the player">
</p>

---

When official subtitles aren't up yet and only auto-CC exists, the Korean subtitles burned into the picture are actually the original text the editor wrote — reading those is more accurate than reading auto-recognition.

Hustle Orange runs a video offline, once: download → extract frames and crop the subtitle bands → local Korean OCR → merge into timed segments → translate → produce a Tampermonkey script or a custom player page. **No Live capture, no uploading the video, no waiting for official subtitles.**

**New here? Start with [開始這裡.en.md](開始這裡.en.md)** — three paths, just pick one.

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
| **A. Gemini translates the SRT** (smoothest) | Paste the whole `.ko.srt` to Gemini, keep the numbering and timestamps, translate only the text; look up player names with `cli.py glossary search`. Import the result with `cli.py mount --ko-srt --zh-srt` to produce the Chinese script — if the segment counts don't match, it stops and tells you by how many |
| **B. Translation file** | Write the translation one segment per line into `.zh.txt` and re-run oneclick; the alignment check blocks overall misalignment |
| **C. Mac local translation** | `mac/` SubTranslate (Apple Translation), untested |

The glossary lives in `glossary/`: League of Legends champion names, LCK player nicknames and real names, and everyday Korean terms. Use `cli.py glossary list|search|apply` to look up and apply them, so names don't get translated crooked.

## How it works

```
YouTube link
  → yt-dlp downloads 480p video-only (samples only 2fps; no audio or 60fps needed)
  → ffmpeg extracts one frame every 0.5 seconds, crops two subtitle bands (dialogue band / [bracketed notes] band)
  → local Korean OCR (RapidOCR PP-OCRv5, recognition only, no detection; unchanged frames are skipped)
  → identical text merges into time segments (multi-frame voting washes out misreads)
  → translation (guarded by the alignment check)
  → Tampermonkey script / SRT / ASS / player page
```

Measured (first 180 seconds of a sample video, ordinary desktop CPU): total time about 177 seconds, OCR trigger skipped 34% of frames; segment text similarity between 480p and 720p was 0.92 — switch to 720p for channels with small subtitles.

Every step lives in a single CLI (`doctor` / `setup` / `calibrate` / `download` / `ocr` / `srt` / `glossary` / `mount` / `player` / `serve` / `oneclick` / `verify`), each supporting `--json`, exit 0 on success, and a clear reason on failure. The only manual steps are installing Tampermonkey (a browser action) and the translation itself.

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

## Known limitations

- Subtitle band positions are tuned to the sample channel's burned-in subtitles; a different channel needs the bands recalibrated
- Korean spacing occasionally sticks together and speaker names are occasionally misread; multi-frame voting and translation correction handle it
- Translation is not fully automatic: Chinese goes through one of the three paths above
- Live streams don't work — wait until the video is up and downloadable; the upside is accurate timestamps and re-runnable runs
- The native Mac version and the Windows flow are untested


## License

Not finalized yet. Please check before redistributing or using commercially.
