# GEMINI.md — 趕橘 Hustle Orange v2.1 專案 context

版本 2.1（2026-12-24）。Windows 不要用 Gemini App（無綁資料夾），改開 Antigravity IDE（首選）或 Muse；Mac Gemini 可綁資料夾照舊。現行狀況見 `狀態.md`。

Gemini／Antigravity 開這個專案時自動讀入。跑管線前先切「任務模式」。

## 規則
- 全部步驟走單一 CLI：`app/cli.py` 子命令
  doctor/setup/calibrate/download/ocr/srt/glossary/mount/player/serve/
  oneclick/verify/tm/library，每支加 `--json`、看 exit code，非 0 停下講哪一步。
- 不要手打 brew/winget/venv/pip/ffmpeg/http.server，CLI 都包好了。
- 翻譯不用查詞彙庫：完整詞庫（767 條）已由 CLI 在產出 `.todo.txt`
  時自動套用專名（選手暱稱→英文 ID、本名→中文名、英雄→中文名、
  隊名）。不要逐詞跑 `glossary search`，不要手開 `glossary/*.csv`。
- 翻譯直接翻 `.todo.txt` 每段剩下的韓文，一段一行寫進 `.zh.txt`
  （空行保留、已套用的 ID／中文名原樣保留）；行尾 `||` 後是韓文
  原文，僅供對照、不要翻進去。時間軸不改、段數必須相等。
- 翻譯記憶 TM：`.todo.txt` 檔頭有命中統計；標 `[TM]` 的段已填好
  譯文，直接抄進譯文檔、不要重翻；附 `[TM~%]` 的是相似句參考譯文，
  參考改寫。`.zh.draft.txt` 已預填命中段，補完空白段改名 `.zh.txt`。
- `verify` 會檢查譯文漏套專名，報錯只修那幾處；通過後自動把
  韓中段落入翻譯記憶（`work/tm.json`），下支同頻道影片命中更多。
  查記憶用 `cli.py tm list|search|stats`，不要手開 tm.json。
- 不上傳影片到任何網站，OCR 在本機跑；播放頁用 CLI serve 給連結，
  不要叫使用者雙擊開檔（file:// 錯誤 153）。

## 高頻專名表（59 條，對照用；完整詞庫已自動套用）
기인→Kiin · 캐니언→Canyon · 제카→Zeka · 구마유시→Gumayusi · 라이프→Life · 커리어→Career · 김기인→金基仁 (Kiin) · 김건부→金建敷 (Canyon) · 김건우→金建宇 (Zeka) · 이민형→李珉炯 (Gumayusi) · 김정민→金正敏 (Life) · 오형석→Career · 페이커→Faker · 쵸비→Chovy · 룰러→Ruler · 오너→Oner · 도란→Doran · 페이즈→Peyz · 케리아→Keria · 이상혁→李相赫 (Faker) · 정지훈→鄭志勳 (Chovy) · 박재혁→朴載赫 (Ruler) · 문현준→文炫竣 (Oner) · 최현준→崔玄準 (Doran) · 김수환→金修奐 (Peyz) · 류민석→柳岷析 (Keria) · 한화생명→Hanwha Life (HLE) · 월즈→世界賽 · 우승→冠軍 · 결승→決賽 · 선수→選手 · 감독→教練 · 코치→教練 · 팀→隊伍 · 경기→比賽 · 세트→局/組 · 탑→上路 · 정글→打野 · 미드→中路 · 원딜→AD · 서폿→輔助 · 한타→團戰 · 바론→巴龍 · 전령→先鋒 · 포탑→防禦塔 · 점멸→閃現 · 궁→大絕 · 킬→擊殺 · 데스→死亡 · 어시→助攻 · 솔킬→單殺 · 로밍→遊走 · 시야→視野 · 와드→眼 · 밴픽→BP · 승률→勝率 · 팬→粉絲 · 응원→應援 · 해설→解說
