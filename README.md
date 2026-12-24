<p align="center">**繁體中文** | [English](README.en.md) | [Tiếng Việt](README.vi.md)</p>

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
| **A. Gemini 翻 SRT**（最順手） | 把 `.ko.srt` 整份貼給 Gemini，保留序號與時間軸、只翻文字；選手名用 `cli.py glossary search` 查。翻好用 `cli.py mount --ko-srt --zh-srt` 匯入產中文腳本，段數不符會擋下並講差幾段 |
| **B. 翻譯檔** | 譯文一段一行寫進 `.zh.txt`，重跑 oneclick；對齊檢查會擋整體錯位 |
| **C. Mac 本機翻譯** | `mac/` 的 SubTranslate（Apple Translation），未實測 |

詞彙庫在 `glossary/`：英雄聯盟英雄名、LCK 選手暱稱與本名、韓國日常用語。用 `cli.py glossary list|search|apply` 查與套用，名字才不會翻歪。

## 怎麼運作

```
YouTube 連結
  → yt-dlp 下載 480p 純影像（只抽 2fps，不需要音訊和 60fps）
  → ffmpeg 每 0.5 秒抽一幀，裁兩條字幕帶（對話帶 / [括號說明] 帶）
  → 本機韓文 OCR（RapidOCR PP-OCRv5，只辨識不偵測；畫面沒變的幀跳過）
  → 相同文字合併成時間段（多幀投票洗掉誤讀）
  → 翻譯（對齊檢查把關）
  → Tampermonkey 腳本 / SRT / ASS / 播放頁
```

實測（範例影片前 180 秒，一般電腦 CPU）：總耗時約 177 秒，OCR 觸發跳過 34% 的幀；480p 與 720p 段落文字相似度 0.92，字幕小的頻道再切 720p。

全部步驟收在單一 CLI（`doctor` / `setup` / `calibrate` / `download` / `ocr` / `srt` / `glossary` / `mount` / `player` / `serve` / `oneclick` / `verify`），每支支援 `--json`，成功 exit 0、失敗講清楚原因。唯一手動步是 Tampermonkey 安裝（瀏覽器操作）與翻譯本身。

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

## 已知限制

- 字幕帶位置照範例頻道的燒錄字幕調校，換頻道要重新校準帶位置
- 韓文空格偶爾黏連、說話者名字偶爾誤讀，靠多幀投票與翻譯校正
- 翻譯不是全自動：中文要走上面三條路之一
- 直播不行——要等影片上架能下載；好處是時間軸算得準、可以重跑
- Mac 原生版與 Windows 流程未實測


## 授權

尚未定版。散布或商用前請先確認。
