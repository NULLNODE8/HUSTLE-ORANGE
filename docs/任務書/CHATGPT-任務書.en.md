# Task brief for ChatGPT (Codex): run the 趕橘 Hustle Orange subtitle pipeline automatically

Languages: [繁體中文](CHATGPT-任務書.md) · [English](CHATGPT-任務書.en.md) · [Tiếng Việt](CHATGPT-任務書.vi.md)

**Use Codex inside the ChatGPT desktop app, not regular chat.** Codex is merged into the ChatGPT desktop app (Mac / Windows): download from https://chatgpt.com/download (Windows via Microsoft Store, or `winget install --id 9PLM9XGG6VKS -s msstore` in PowerShell), sign in, pick **Codex** in the sidebar, open the Hustle Orange folder (Local mode, runs right in the folder), then paste the block below. Regular ChatGPT chat / web cannot open a local folder or run the CLI. Free-plan quota and availability follow OpenAI's current terms (checked 2026-12-24: desktop app includes Codex and works on the free plan; quota not measured here).

Paste the whole block below into Codex and it can run the entire pipeline by itself.
Prerequisite: Python 3.11+ on Mac or Windows (it fills in the rest itself by running cli.py setup).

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
2. No glossary lookup before translating: the .todo.txt from oneclick
   already has proper nouns applied (see translation rules below);
   translate the remaining Korean in each line.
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

Translation rules + frequent proper nouns (no glossary lookup):
- The full glossary (767 entries) is already applied by the CLI when it
  writes .todo.txt (player nicknames→English IDs, real names→Chinese,
  heroes→Chinese, team names). Do not run glossary search per term and
  do not open the CSVs by hand.
- Translation memory (TM): the .todo.txt header shows hit stats;
  segments marked [TM] are prefilled — copy as-is, do not retranslate;
  [TM~%] lines carry a similar-sentence reference to adapt.
  .zh.draft.txt comes prefilled with hits; fill the blanks and rename
  to .zh.txt. A passing verify auto-ingests into work/tm.json.
- Translate the remaining Korean in each .todo.txt line; keep applied
  IDs/names as-is; text after || is the Korean original, reference only.
- The table below is only a frequent-term reference (59 entries);
  verify checks for unapplied proper nouns — fix only what it reports.
기인→Kiin · 캐니언→Canyon · 제카→Zeka · 구마유시→Gumayusi · 라이프→Life · 커리어→Career · 김기인→金基仁 (Kiin) · 김건부→金建敷 (Canyon) · 김건우→金建宇 (Zeka) · 이민형→李珉炯 (Gumayusi) · 김정민→金正敏 (Life) · 오형석→Career · 페이커→Faker · 쵸비→Chovy · 룰러→Ruler · 오너→Oner · 도란→Doran · 페이즈→Peyz · 케리아→Keria · 이상혁→李相赫 (Faker) · 정지훈→鄭志勳 (Chovy) · 박재혁→朴載赫 (Ruler) · 문현준→文炫竣 (Oner) · 최현준→崔玄準 (Doran) · 김수환→金修奐 (Peyz) · 류민석→柳岷析 (Keria) · 한화생명→Hanwha Life (HLE) · 월즈→世界賽 · 우승→冠軍 · 결승→決賽 · 선수→選手 · 감독→教練 · 코치→教練 · 팀→隊伍 · 경기→比賽 · 세트→局/組 · 탑→上路 · 정글→打野 · 미드→中路 · 원딜→AD · 서폿→輔助 · 한타→團戰 · 바론→巴龍 · 전령→先鋒 · 포탑→防禦塔 · 점멸→閃現 · 궁→大絕 · 킬→擊殺 · 데스→死亡 · 어시→助攻 · 솔킬→單殺 · 로밍→遊走 · 시야→視野 · 와드→眼 · 밴픽→BP · 승률→勝率 · 팬→粉絲 · 응원→應援 · 해설→解說

Red lines:
- Do not upload the video to any website; OCR runs locally
- Never change the timestamps yourself; translation only swaps the text
- Subtitle band positions follow the example-channel calibration values in the README; for a different channel, run cli.py calibrate first, check the overlay, and pass coordinates with --strips if it is off — do not edit pipeline.py
- If it will not run, stop and say which step and what the error message is; do not guess your way around it

---
