<p align="center"><strong>繁體中文</strong> | <a href="README.en.md">English</a> | <a href="README.vi.md">Tiếng Việt</a></p>

<p align="center">
  <img src="icon/hustle-orange-128.png" width="128" alt="趕橘 Hustle Orange">
</p>

<h1 align="center">趕橘 Hustle Orange</h1>

<p align="center">
  <strong>趕在字幕之前出來。</strong><br>
  把 YouTube 影片裡燒錄的韓文字幕讀出來、翻成繁體中文，再掛回播放器。
</p>

> 官方字幕還沒來？沒關係，趕橘先跑！🏃🍊
> 它把影片上燒好的韓文字幕一顆顆讀下來、翻成中文，再掛回播放器——你只要丟一個 YouTube 網址，剩下的交給這顆趕路的橘子。

<p align="center">
  <img src="github-intro.webp" width="960" alt="趕橘介紹動畫：傳 YouTube 網址，讀燒錄韓文字幕、翻譯對齊、掛回播放器">
</p>

---

> **v2**：下載器改為自寫 Innertube 模組（純標準庫）當主線，不依賴第三方下載工具；主線失敗時自動走備案鏈（見下「下載備案鏈」）。其餘功能與舊版相同。
> 已接 VERI 白模型登記（candidate，`veri-manifest.json`＋`veri-canvas.html`；播放頁引用 `fx:subtitle-editorial-player`）。

官方字幕還沒上、只有自動 CC 的時候，燒錄在畫面上的韓文字幕其實是剪輯寫好的原文——讀它，比讀自動辨識準。

趕橘離線跑一次影片：下載 → 抽幀裁字幕帶 → 本機韓文 OCR → 合併成有時間軸的段落 → 翻譯 → 產出 Tampermonkey 腳本或自製播放頁。**不用 Live、不用上傳影片、不用等官方字幕。**

**第一次來先看 [開始這裡.md](開始這裡.md)**，三條路用選的。

## 兩種用法

### 我只想看字幕（觀眾）

不用跑任何程式。製作者給你一個 `.user.js` 檔案：

1. Chrome 安裝 [Tampermonkey](https://www.tampermonkey.net/) 擴充功能
2. 打開 `chrome://extensions` → Tampermonkey「詳細資料」→ 開啟「**允許使用者指令碼**」（沒開這步，腳本看起來啟用但不會生效，是最容易卡住的地方）
3. 把 `.user.js` 拖進 Chrome 視窗，跳出安裝頁按「安裝」
4. 開影片、重新整理、按播放——中文字幕出現，暫停和拖進度自動同步

不想裝擴充功能，也可以開製作者給的**播放頁**：單檔 HTML，中文顯示在影片下方字幕條，附字幕稿點句跳轉。注意不要直接雙擊開檔（file:// 會被 YouTube 擋、錯誤 153）——把檔案丟給你的 AI，叫它跑 `cli.py serve` 起本機伺服器給你連結；播放頁也會自己偵測並跳引導卡。

### 我想做字幕（製作者）

**最省事：交給 AI 跑。** 先把 Gemini／Antigravity 切到「任務模式」（能執行指令、讀寫檔案的那種；一般聊天／快速模式只會回文字、跑不了 CLI），在 Antigravity（或同類工具）開這個資料夾、輸入「開始」，把 YouTube 網址傳給它（沒傳它會主動問，先複述標題確認才跑）。它會自己讀任務書、檢查環境、補齊缺的工具、跑管線並翻譯。你只要傳網址、用選的回答、按許可。

**自己跑：**

```bash
# 需求：Python 3.11+（其餘 CLI 自動補）
python3 app/cli.py setup --json     # 建 .venv、裝套件、補 ffmpeg
python3 app/cli.py doctor --json    # 複查環境

# 貼連結，一鍵產出韓文腳本 + SRT
.venv/bin/python app/cli.py oneclick https://youtu.be/VIDEO_ID --json
```

OCR 模型（約 13 MB）第一次跑自動下載，之後離線可跑。Windows 指令見 [詳細說明](詳細說明.md)（未實測）。

## 翻成中文

`oneclick` 先產韓文版，中文三條路擇一：

| 路線 | 做法 |
|---|---|
| **A. Gemini 翻 SRT**（最順手） | 把 oneclick 產出的 `.todo.txt` 整份貼給 Gemini（專名已自動套用詞彙庫，不用查表），保留序號與時間軸、只翻剩下的韓文。翻好用 `cli.py mount --ko-srt --zh-srt` 匯入產中文腳本，段數不符會擋下並講差幾段 |
| **B. 翻譯檔** | 譯文一段一行寫進 `.zh.txt`，重跑 oneclick；對齊檢查會擋整體錯位 |
| **C. Mac 本機翻譯** | `mac/` 的 SubTranslate（Apple Translation），未實測 |

詞彙庫在 `glossary/`（767 條）：英雄名、LCK 選手暱稱與本名、韓國日常用語。產出 `.todo.txt` 時 CLI 自動套用專名，翻譯不用逐詞查；`verify` 檢查漏套。專案根目錄 `GEMINI.md` 讓 Gemini 開專案自動讀入規則與高頻專名表。

翻譯記憶在 `work/tm.json`：`verify` 通過的韓中段落自動入庫，下次產 `.todo.txt` 時完全命中的段直接填譯文標 `[TM]`（不用重翻，`.zh.draft.txt` 已預填），高相似段附 `[TM~%]` 參考譯文。檔頭有命中統計；管理用 `cli.py tm list|search|stats|ingest`。同頻道影片做越多、命中越多。

## 怎麼運作

```
YouTube 連結
  → 自寫下載器下載 480p 純影像（只抽 2fps，不需要音訊和 60fps）
  → ffmpeg 每 0.5 秒抽一幀，裁兩條字幕帶（對話帶 / [括號說明] 帶）
  → 本機韓文 OCR（RapidOCR PP-OCRv5，只辨識不偵測；畫面沒變的幀跳過）
  → 相同文字合併成時間段（多幀投票洗掉誤讀）
  → 翻譯（對齊檢查把關）
  → Tampermonkey 腳本 / SRT / ASS / 播放頁
```

自動化測試 46 支全過；詞彙庫 767 條。

實測（範例影片前 180 秒，一般電腦 CPU）：總耗時約 177 秒，OCR 觸發跳過 34% 的幀；480p 與 720p 段落文字相似度 0.92，字幕小的頻道再切 720p。

下載速度對照（2026-12-24，同一支 25 分鐘影片、≤480p/30fps 純影像、同一網路）：第一輪各成功跑次中位兩邊同為 82 秒（舊版 0.93 MB/s、v2 1.02 MB/s）；第二輪隨機交替各跑 5 次，成功跑次統計如下，失敗照實記錄不重跑：

| 第二輪 | 成功率 | 中位耗時 | 平均耗時 | 中位速度 |
|---|---|---|---|---|
| 舊版 yt-dlp（76.0 MB AV1） | 3/5 | 51.3 秒 | 47.6 秒 | 1.48 MB/s |
| v2 自寫下載器（83.5 MB VP9） | 3/5 | 46.8 秒 | 46.0 秒 | 1.79 MB/s |

兩邊成功率相同、速度差距在網路波動誤差內，不分勝負；失敗多為 YouTube 間歇 403。v2 因此加備案鏈（主線失敗→yt-dlp 備案→headless browser 備案），把單案成功率換成整鏈成功率。

下載備案鏈（主線偶發串流 HTTP 403，實測 5 跑成功 3，所以加備案）：① 自寫 Innertube 主線 → ② yt-dlp（只有機器上已裝才用，外部工具呼叫、不 import、不自動安裝、不在 requirements；格式條件同主線 ≤480p／fps≤30 優先／純影像／mp4）→ ③ 無頭瀏覽器＋ffmpeg（開 YouTube 頁攔播放器自己請求的 googlevideo 串流 URL，再下載並 remux 成 mp4；引擎用系統 Chromium/Chrome，控制層自寫 CDP，不依賴 Playwright/Puppeteer，系統沒裝瀏覽器時此備案不可用）。`doctor` 會顯示兩個備案有無，缺了不擋主線；成功時 `--json` 的 `method` 欄位講明用哪一案，全敗時錯誤與 `attempts` 逐案講失敗原因。

全部步驟收在單一 CLI（`doctor` / `setup` / `calibrate` / `download` / `ocr` / `srt` / `glossary` / `mount` / `player` / `serve` / `oneclick` / `verify` / `tm` / `library`），每支支援 `--json`，成功 exit 0、失敗講清楚原因。唯一手動步是 Tampermonkey 安裝（瀏覽器操作）與翻譯本身。

## 專案結構

```
app/          管線與 CLI（下載、OCR、合併、掛載、播放頁產生器）
mac/          Mac 原生版（Vision OCR + Apple Translation，未實測）
glossary/     詞彙庫（英雄、選手、日常用語）
skill/        給 AI 的操作技能包
icon/         奔跑橘子 icon（主題色 #E89341 取樣自 icon）
*-任務書.md   貼給 Gemini / Grok / Muse 的完整任務書
*-教學.html   圖文教學（瀏覽器打開）
github-intro.html        介紹動畫（單檔，瀏覽器打開就播）
github-intro.webp        介紹動畫 WebP（GitHub 說明頂部那支）
github-intro-scenes.json 介紹動畫文案正本（改文案改這裡）
index.html   範例播放頁（佔位影片＋範例字幕，看介面用；真影片用 cli.py player 產）
```

## 歷史層

每次用 `cli.py player` 產播放頁，會自動登記進播放頁同目錄的 `library.json`（影片、標題、日期、段數、封面）。開播放器最上方「歷史作品」列就能看到之前做好的，點一筆直接切換過去；目前這支會標示。瀏覽器匯入的字幕與播放器設定（顯示模式、字體、字幕深淺、字級、專注觀看）存在瀏覽器 IndexedDB，重整與重開瀏覽器都保存。手動管理：`cli.py library list|add|remove`。歷史檔壞掉或不存在時面板顯示空狀態，不影響播放。

## 已知限制

- 字幕帶位置照範例頻道的燒錄字幕調校，換頻道要重新校準帶位置
- 韓文空格偶爾黏連、說話者名字偶爾誤讀，靠多幀投票與翻譯校正
- 翻譯不是全自動：中文要走上面三條路之一
- 直播不行——要等影片上架能下載；好處是時間軸算得準、可以重跑
- Mac 原生版與 Windows 流程未實測


## 授權

MIT License，見 [LICENSE](LICENSE)。自由使用、修改、散布與商用，保留版權聲明即可。
