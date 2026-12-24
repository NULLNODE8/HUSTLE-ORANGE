# 安裝（Mac／Windows）

Python 管線跨平台：RapidOCR／ONNX Runtime 都有 Windows 版。
Mac 原生版（`mac/` Swift，Vision＋Apple Translation）只有 Mac 能跑，
且未在 Mac 實測；Windows 翻譯走 Gemini／Antigravity，
**Windows 流程未實測**，以下指令依工具官方安裝方式寫。

## 全部 CLI 化：doctor + setup

唯一前提是 Python 3.11+（沒有才手動裝：Mac
`brew install python@3.12`、Windows `winget install Python.Python.3.12`）。
其餘 agent 直接跑：

```
python3 app/cli.py doctor --json   # 查缺什麼（Windows: py）
python3 app/cli.py setup --json    # 自動補齊
.venv/bin/python app/cli.py doctor --json   # 複查
```

setup 做的事：建 .venv、pip install -r requirements.txt + certifi；
沒有系統 ffmpeg 時 pip install imageio-ffmpeg 並把內附 binary
連結進 .venv/bin/ffmpeg（沒 Homebrew 的繞法，不用叫使用者去裝）。
doctor／setup 純標準庫，系統 Python 就能跑。

之後所有指令把 `.venv/bin/python` 換成 `.venv\Scripts\python`
（Windows，未實測），路徑斜線換反斜線，其餘相同。
Tampermonkey 用 Chrome／Edge，一樣要開「允許使用者指令碼」。

## 共同注意

- Python 3.11+ 是唯一外部前提；ffmpeg／yt-dlp／OCR 套件由
  `cli.py setup` 補齊，不在 zip 裡。
- OCR 模型（約 13MB）第一次跑自動下載，需要網路；
  之後離線可跑。下載影片當然也要網路。
- SSL 憑證有問題的環境（公司代理等）下載會失敗，
  `download`／`oneclick` 有 `--no-check-certificates` 可開，
  一般環境不要開。
