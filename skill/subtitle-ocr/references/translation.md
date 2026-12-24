# 翻譯規則與詞彙庫

翻譯前先用 CLI 查詞彙庫（不用手開 CSV，行數以檔案最新版為準）：

```
.venv/bin/python app/cli.py glossary list --json
.venv/bin/python app/cli.py glossary search <韓文詞> --json
# 翻譯檔還留韓文名字時整份套用修掉：
.venv/bin/python app/cli.py glossary apply --in <翻譯.srt> --out <修正.srt> --json
```

四份表：

- `英雄聯盟_glossary.csv`：英雄韓文名 → 中文名
- `LCK選手 韓轉英_glossary.csv`：選手暱稱韓文 → 英文 ID
- `LCK選手韓文轉中文_glossary.csv`：選手本名韓文 → 中文名(ID)
- `韓國用語_glossary.csv`：韓國日常用語 → 中文（補齊中，以檔案為準）

套用順序：選手暱稱換英文 ID（保留英文）、英雄換中文名、本名換中文名(ID)；隊名與專有名詞保留。

規則：

- 時間軸與序號原樣保留，只翻文字；不要合併或拆分段落，
  段數必須與韓文 SRT 相同。
- OCR 誤讀順手校正：名字讀歪（多讀字母照上下文還原）、
  空格黏連；讀不懂的碎句留空，不要編。
- 口語自然，不要加說明，只輸出 SRT 內容。
- 給 Gemini 的建議提示詞見 README「翻成中文」A 路。
- Windows 沒有 Apple Translation，翻譯走 Gemini／Antigravity 等
  外部模型；Mac 可用 Apple Translation（未實測品質）。

匯入翻譯：

```
.venv/bin/python app/cli.py mount --ko-srt <韓文.srt> --zh-srt <翻譯.srt> \
  --video-id <影片ID> --out <輸出.zh.user.js> --json
```

時間軸用韓文版、只換文字；段數不符會報錯停下並講差幾段。
解析容忍序號缺漏、空白行、`.` 時間格式、MM:SS、code fence。
