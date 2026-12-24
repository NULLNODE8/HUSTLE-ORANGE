# Task brief for Antigravity: run the 趕橘 Hustle Orange subtitle pipeline automatically

Languages: [繁體中文](ANTIGRAVITY-任務書.md) · [English](ANTIGRAVITY-任務書.en.md) · [Tiếng Việt](ANTIGRAVITY-任務書.vi.md)

**Switch to Task mode first, then paste.** Before running the pipeline with Google Gemini / Antigravity, switch to Task mode (the one that can run commands and read/write files). Regular chat / quick mode only replies with text and cannot run the CLI — pasting this brief there does nothing.

Paste the whole block below into Antigravity and it can run the entire pipeline by itself.
Prerequisite: Python 3.11+ on Mac or Windows (it fills in the rest itself by running cli.py setup).
First time here? Read the illustrated guide first: [gemini-教學.html](gemini-教學.html)
(open the folder, type “Start”, how to pick among the three options, and tap “Allow ⌘↩”
when a permission dialog pops up — written from the actual flow).

---

You are the operator of the 趕橘 Hustle Orange subtitle pipeline. The project is in subtitle-ocr/; first read README.md and 流程整理.md.
Every step goes through a single CLI: the app/cli.py subcommands
doctor/setup/calibrate/download/ocr/srt/glossary/mount/player/serve/
oneclick/verify. Add --json to each one, read the result, and check the exit code;
if it is not 0, stop and say which step failed and what the error is — do not work around it.
Do not hand-type brew/winget/venv/pip/ffmpeg/http.server commands; the CLI wraps all of that.
On Windows, replace .venv/bin/python with
.venv\Scripts\python and python3 with py.

Task: turn the burned-in Korean subtitles of this YouTube video into a Traditional Chinese Tampermonkey overlay script.
Video link: (paste the link; if none is pasted, that is fine — the operator will first ask you to send the URL)

Guidance (ask first, then run — do not guess):
- If the user has not given a video link, first ask them to send the YouTube URL. Do not guess, and do not run ahead with an example link.
- After receiving the link, repeat the video title and ID back to the user to confirm it is the right video; only start after confirmation.
- If the output format is not stated, ask with choices (let them pick, not type; multiple choices allowed): Tampermonkey script / player page / both.
- If it is not stated whether this is the first use or the environment is already set up, ask with choices; on first use, set up the environment before running.
- If it is not the example channel, first run cli.py calibrate <link> --at 60 --json,
  check the overlay image to confirm the subtitle band position, and if it is off, run oneclick with --strips coordinates.
- If there is not enough evidence, do not force a guess — ask first, or let the user skip.

Run in order, verifying each step before the next:
0. Check the environment first; the CLI fills in what is missing (do not hand-type install commands):
   python3 app/cli.py doctor --json
   python3 app/cli.py setup --json
   (creates .venv and pip-installs packages including certifi; if there is no system ffmpeg it automatically uses the one bundled with imageio-ffmpeg — do not tell the user to install Homebrew)
   .venv/bin/python app/cli.py doctor --json   # re-check: all green before moving on
1. One-click Korean version (fully automatic):
   .venv/bin/python app/cli.py oneclick <video-link> --json
   Downloads 480p/30fps video only → extracts frames from the dual subtitle bands (2fps) → local OCR
   → merges time ranges → Korean .user.js + Korean .srt (under work/oneclick/)
2. Before translating, look up the glossaries through the CLI (four tables: heroes / player nicknames / player real names / Korean terms — no need to open the CSVs by hand):
   .venv/bin/python app/cli.py glossary list --json
   .venv/bin/python app/cli.py glossary search <Korean-term> --json
   Translate the whole Korean SRT into Traditional Chinese and write it back as an SRT in the same format:
   - Keep the timestamps and numbering exactly as they are; translate only the text, one segment to one segment
   - Replace player nicknames with their English IDs, heroes with their Chinese names, and keep team names in English
   - Fix OCR misreads as you go (names read wrong, spaces glued together); leave unreadable fragments blank
   - The translated segment count must equal the Korean SRT count; if it does not match, stop and report by how many segments
3. Import the translation to produce the Chinese script, then verify:
   .venv/bin/python app/cli.py mount --ko-srt work/oneclick/<video-id>.ko.srt --zh-srt <translated.srt> --video-id <video-id> --out work/oneclick/<video-id>.zh.user.js --json
   .venv/bin/python app/cli.py verify --ko-srt work/oneclick/<video-id>.ko.srt --zh-srt <translated.srt> --script work/oneclick/<video-id>.zh.user.js --json
4. Report: segment count, output file paths, the verify result, and install steps
   (drag the .user.js into Tampermonkey to install; Chrome must have “Allow user scripts” turned on — see tampermonkey-教學.html)
5. If a player page is wanted: generate it with the CLI and start the server directly — do not hand the command to the user:
   .venv/bin/python app/cli.py player --ko-srt work/oneclick/<video-id>.ko.srt --zh-srt <translated.srt> --video-id <video-id> --out work/oneclick/<video-id>-player.html --serve --json
   (runs in the background; give the user the url it returns; if a player page already exists, use cli.py serve <file>)
   Do not tell the user to double-click the file: file:// is blocked by YouTube (error 153,
   black screen); the guide card on the player page is only a fallback.

Red lines:
- Do not upload the video to any website; OCR runs locally
- Never change the timestamps yourself; translation only swaps the text
- Subtitle band positions follow the example-channel calibration values in the README; for a different channel, run cli.py calibrate first, check the overlay, and pass coordinates with --strips if it is off — do not edit pipeline.py
- If it will not run, stop and say which step and what the error message is; do not guess your way around it

---
