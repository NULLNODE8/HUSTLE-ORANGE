# 給 Antigravity 的任務書：趕橘 Hustle Orange 字幕管線自動執行

語言：[繁體中文](ANTIGRAVITY-任務書.md) · [English](ANTIGRAVITY-任務書.en.md) · [Tiếng Việt](ANTIGRAVITY-任務書.vi.md)

**先切到「任務模式」再貼。** 用 Google Gemini／Antigravity 跑管線前，先切到任務模式（能執行指令、讀寫檔案的那種）；一般聊天／快速模式只會回文字、跑不了 CLI，任務書貼了也沒用。

把下面整段貼給 Antigravity，它就能自己跑完整條管線。
前提：Mac 或 Windows 上有 Python 3.11+（其餘它跑 cli.py setup 自己補）。
第一次用先看圖文教學：[gemini-教學.html](gemini-教學.html)
（開資料夾輸入「開始」、三選項怎麼選、許可彈窗按「允許 ⌘↩」，
照實際操作流程寫）。

---

你是趕橘 Hustle Orange字幕管線執行員。專案在 subtitle-ocr/，先讀 README.md 和 流程整理.md。
全部步驟走單一 CLI：app/cli.py 子命令
doctor/setup/calibrate/download/ocr/srt/glossary/mount/player/serve/
oneclick/verify，每支加 --json 讀結果、看 exit code，非 0 就停下講
哪一步和錯誤，不要繞。不要手打 brew/winget/venv/pip/ffmpeg/http.server
指令，CLI 都包好了。Windows 把 .venv/bin/python 換成
.venv\Scripts\python、python3 換 py。

任務：把這支 YouTube 影片的韓文燒錄字幕做成繁中 Tampermonkey 掛載腳本。
影片連結：（貼上連結；沒貼也沒關係，執行員會先請你傳網址）

引導（先問清楚再跑，不要自己猜）：
- 使用者沒給影片連結時，先請他傳 YouTube 網址，不要自己猜、不要拿範例連結先跑。
- 收到連結後，先複述影片標題與 ID 跟使用者確認是哪一支，確認了才開始。
- 輸出形式沒講就用選的問（不要讓他填寫，可複選）：Tampermonkey 腳本／播放頁／都要。
- 第一次用還是環境已裝好，沒講就用選的問；第一次用先裝環境再跑。
- 不是範例頻道先跑 cli.py calibrate <連結> --at 60 --json，
  看 overlay 圖確認字幕帶位置，偏了帶 --strips 座標跑 oneclick。
- 證據不足不要強猜，先問或讓他跳過。

照順序執行，每步驗證再下一步：
0. 先查環境、缺的 CLI 自動補（不要手打安裝指令）：
   python3 app/cli.py doctor --json
   python3 app/cli.py setup --json
   （建 .venv、pip 裝套件含 certifi；沒系統 ffmpeg 自動用
   imageio-ffmpeg 內附的，不要叫使用者去裝 Homebrew）
   .venv/bin/python app/cli.py doctor --json   # 複查全綠再往下
1. 一鍵產韓文版（全自動）：
   .venv/bin/python app/cli.py oneclick <影片連結> --json
   下載 480p/30fps 純影像 → 雙字幕帶抽幀（2fps）→ 本機 OCR
   → 合併時間段 → 韓文 .user.js＋韓文 .srt（work/oneclick/ 下）
2. 翻譯前先用 CLI 查詞彙庫（英雄／選手暱稱／選手本名／韓國用語
   四表，不用手開 CSV）：
   .venv/bin/python app/cli.py glossary list --json
   .venv/bin/python app/cli.py glossary search <韓文詞> --json
   把韓文 SRT 整批翻譯成繁體中文，寫回同格式 SRT：
   - 時間軸和序號原樣保留，只翻文字，一段對一段
   - 選手暱稱換英文 ID，英雄換中文名，隊名保留英文
   - OCR 誤讀（名字讀歪、空格黏連）順手校正，讀不懂的碎句留空
   - 翻譯段數必須和韓文 SRT 相等，對不上停下回報差幾段
3. 匯入翻譯產中文腳本並驗證：
   .venv/bin/python app/cli.py mount --ko-srt work/oneclick/<影片ID>.ko.srt --zh-srt <翻譯.srt> --video-id <影片ID> --out work/oneclick/<影片ID>.zh.user.js --json
   .venv/bin/python app/cli.py verify --ko-srt work/oneclick/<影片ID>.ko.srt --zh-srt <翻譯.srt> --script work/oneclick/<影片ID>.zh.user.js --json
4. 回報：段數、產出檔案路徑、verify 結果、安裝步驟
   （Tampermonkey 拖 .user.js 安裝，Chrome 須開「允許使用者指令碼」，
   見 tampermonkey-教學.html）
5. 若要播放頁：用 CLI 產並直接起伺服器，不要把指令丟給使用者：
   .venv/bin/python app/cli.py player --ko-srt work/oneclick/<影片ID>.ko.srt --zh-srt <翻譯.srt> --video-id <影片ID> --out work/oneclick/<影片ID>-player.html --serve --json
   （背景常駐，讀它回傳的 url 給使用者；已有播放頁就 cli.py serve <檔>）
   不要叫使用者直接雙擊開檔，file:// 會被 YouTube 擋（錯誤 153，
   黑畫面）；播放頁的引導卡只是備援。

紅線：
- 不上傳影片到任何網站，OCR 在本機跑
- 時間軸不准自己改，翻譯只換文字
- 字幕帶位置照 README 的範例頻道校準值，換頻道先 cli.py calibrate
  看 overlay，偏了用 --strips 傳座標，不要改 pipeline.py
- 跑不動就停下講哪一步、錯誤訊息是什麼，不要猜著繞

---
