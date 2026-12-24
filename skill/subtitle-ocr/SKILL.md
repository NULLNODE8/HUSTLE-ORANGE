---
name: subtitle-ocr
description: 趕橘 Hustle Orange——把 YouTube 韓文燒錄字幕做成繁中字幕並掛回播放器。當使用者給 YouTube 連結、影片只有燒錄韓文字幕或只有自動 CC、沒有官方中文字幕、想看韓文影片（LCK 等）配中文字幕、或要產 Tampermonkey 字幕腳本/SRT 時使用。離線批次：下載 480p/30fps 純影像、圈定字幕帶抽幀、本機 OCR 讀燒錄字幕、合併時間段、翻譯、掛載。不上傳影片、不用等官方字幕。
---

# 趕橘 Hustle Orange（subtitle-ocr）：燒錄字幕 OCR → 翻譯 → 掛載

Skill name 保留 `subtitle-ocr`（描述性、好觸發、既有引用不斷）；品牌名趕橘 Hustle Orange 用在標題與產出頁面。

專案根目錄有 `app/cli.py` 單一 CLI 入口，全部步驟走子命令，
每支支援 `--json`（結果 JSON 在 stdout、進度在 stderr）、
成功 exit 0、失敗 exit 非 0 並講清楚。不要手打 brew/winget/venv/
pip/ffmpeg/http.server 指令，CLI 都包好了。先讀專案 `README.md`。
Windows 用 `.venv\Scripts\python app\cli.py ...`、`python3` 換 `py`。

## 流程骨架（全部 CLI，照序跑）

0. 查環境、補環境：

   ```
   python3 app/cli.py doctor --json
   python3 app/cli.py setup --json
   .venv/bin/python app/cli.py doctor --json
   ```

1. 新頻道先校準字幕帶（範例頻道可跳）：

   ```
   .venv/bin/python app/cli.py calibrate <YouTube連結> --at 60 --json
   ```

   看 overlay 圖，偏了記下座標，oneclick 加 `--strips`。

2. 一鍵產韓文版（全自動，不等翻譯）：

   ```
   .venv/bin/python app/cli.py oneclick <YouTube連結> --json
   ```

   下載 480p/30fps 純影像（備案鏈：Innertube 主線 → yt-dlp 已裝才用 → 無頭瀏覽器攔串流；`--json` 的 `method`/`attempts` 講明用哪案/各案失敗原因）→ 雙字幕帶抽幀（2fps）→ 本機 OCR
   → 合併時間段 → 韓文 `.user.js`＋韓文 `.srt`。

3. 翻譯韓文 SRT 成繁中（先 `cli.py glossary list|search` 查詞彙，
   見 [references/translation.md](references/translation.md)）：
   時間軸與序號原樣保留、只翻文字、段數必須相等。翻譯本身是
   agent／模型的工作，CLI 負責前後對齊與詞彙套用。

4. 匯入翻譯產中文腳本並驗證：

   ```
   .venv/bin/python app/cli.py mount --ko-srt <韓文.srt> --zh-srt <翻譯.srt> \
     --video-id <影片ID> --out <輸出.zh.user.js> --json
   .venv/bin/python app/cli.py verify --ko-srt <韓文.srt> --zh-srt <翻譯.srt> \
     --script <輸出.zh.user.js> --json
   ```

5. 要播放頁就產並直接起伺服器給連結（不要叫使用者雙擊開檔，
   file:// 錯誤 153；已有播放頁用 `cli.py serve <檔>`）：

   ```
   .venv/bin/python app/cli.py player --ko-srt <韓文.srt> --zh-srt <翻譯.srt> \
     --video-id <影片ID> --out <播放頁.html> --serve --json
   ```

6. 回報段數、檔案路徑、安裝步驟（Tampermonkey 安裝是唯一瀏覽器
   手動步，須開「允許使用者指令碼」，見
   [references/tampermonkey.md](references/tampermonkey.md)）。

## 細節索引

- 字幕帶位置校準（換頻道必看）：[references/strips.md](references/strips.md)
- OCR 參數與速度：[references/ocr.md](references/ocr.md)
- 翻譯規則與詞彙庫：[references/translation.md](references/translation.md)
- Tampermonkey 安裝門檻：[references/tampermonkey.md](references/tampermonkey.md)
- 踩過的坑（真實反面例子）：[references/pitfalls.md](references/pitfalls.md)
- Mac／Windows 安裝：[references/install.md](references/install.md)

## 紅線

- 不上傳影片到任何網站，OCR 在本機跑。
- 時間軸不准改，翻譯只換文字；段數對不上就停下回報差幾段。
- 字幕帶座標是範例頻道校準值，換頻道先 cli.py calibrate 看 overlay，偏了用 --strips。
- 每步看 exit code，非 0 停下講哪一步和錯誤訊息，不要猜著繞。
