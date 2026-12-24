"""CLI message catalog: zh (default) / en / vi.

One dict, key -> {lang: template}. Templates use str.format names.
Brand names, numbers and commands are never translated. JSON output
keys stay the same in every language; only message values follow
--lang. Missing keys fall back to zh so a half-translated string can
never crash the CLI.
"""
from __future__ import annotations

LANGS = ("zh", "en", "vi")
DEFAULT_LANG = "zh"


def normalize(lang: str | None) -> str:
    return lang if lang in LANGS else DEFAULT_LANG


def t(lang: str | None, key: str, **kw) -> str:
    entry = MESSAGES[key]
    text = entry.get(normalize(lang)) or entry[DEFAULT_LANG]
    return text.format(**kw) if kw else text


MESSAGES: dict[str, dict[str, str]] = {
    # ---------------------------------------------------------- help
    "prog_desc": {
        "zh": "趕橘 Hustle Orange：燒錄字幕 OCR → SRT → Tampermonkey 掛載，單一 CLI 入口",
        "en": "Hustle Orange: burned-in subtitle OCR -> SRT -> Tampermonkey mount, one CLI entry point",
        "vi": "Hustle Orange: OCR phụ đề cháy -> SRT -> gắn Tampermonkey, một CLI duy nhất",
    },
    "lang_help": {
        "zh": "介面語言 zh/en/vi（預設 zh，可放子命令前或後）",
        "en": "interface language zh/en/vi (default zh; before or after the subcommand)",
        "vi": "ngôn ngữ giao diện zh/en/vi (mặc định zh; để trước hoặc sau lệnh con đều được)",
    },
    "json_help": {
        "zh": "結果以單一 JSON 物件輸出到 stdout",
        "en": "print the result as a single JSON object on stdout",
        "vi": "in kết quả thành một object JSON duy nhất ra stdout",
    },
    "help_download": {
        "zh": "下載 480p/30fps 純影像（不要音訊）",
        "en": "download 480p/30fps video only (no audio)",
        "vi": "tải video 480p/30fps, chỉ hình (không tiếng)",
    },
    "help_section": {
        "zh": "時間範圍如 0-180，測試用",
        "en": "time range like 0-180, for testing",
        "vi": "khoảng thời gian kiểu 0-180, để test",
    },
    "help_no_check_cert": {
        "zh": "SSL 憑證有問題的環境才用，一般不要開",
        "en": "only for environments with broken SSL certificates; normally leave off",
        "vi": "chỉ dùng khi môi trường lỗi chứng chỉ SSL, thường đừng bật",
    },
    "help_ocr": {
        "zh": "抽字幕帶幀 + 本機韓文 OCR → segments.json",
        "en": "extract subtitle-strip frames + local Korean OCR -> segments.json",
        "vi": "cắt khung dải phụ đề + OCR tiếng Hàn tại máy -> segments.json",
    },
    "help_out_prefix": {
        "zh": "輸出前綴", "en": "output prefix", "vi": "tiền tố file xuất",
    },
    "help_workers": {
        "zh": "平行 OCR workers（預設 CPU 核心，上限 8）",
        "en": "parallel OCR workers (default: CPU cores, max 8)",
        "vi": "số worker OCR chạy song song (mặc định theo số nhân CPU, tối đa 8)",
    },
    "help_no_trigger": {
        "zh": "每幀都 OCR（關閉遮罩觸發跳過）",
        "en": "OCR every frame (disable mask-trigger skipping)",
        "vi": "OCR mọi khung hình (tắt bỏ qua theo mặt nạ)",
    },
    "help_strips": {
        "zh": "字幕帶座標 kind:x,y,w,h;...（calibrate 校準後用）",
        "en": "subtitle-strip boxes kind:x,y,w,h;... (after calibrate)",
        "vi": "tọa độ dải phụ đề kind:x,y,w,h;... (dùng sau khi calibrate)",
    },
    "help_srt": {
        "zh": "segments.json → SRT（加 --texts 產翻譯版）",
        "en": "segments.json -> SRT (add --texts for the translated version)",
        "vi": "segments.json -> SRT (thêm --texts để ra bản dịch)",
    },
    "help_texts": {
        "zh": "翻譯檔，一段一行",
        "en": "translation file, one segment per line",
        "vi": "file bản dịch, mỗi đoạn một dòng",
    },
    "help_format": {
        "zh": "輸出格式（both 時 .ass 同名產生）",
        "en": "output format (both also writes a same-name .ass)",
        "vi": "định dạng xuất (both thì xuất thêm .ass cùng tên)",
    },
    "help_mount": {
        "zh": "產 Tampermonkey .user.js（韓文版或中文版）",
        "en": "build the Tampermonkey .user.js (Korean or translated)",
        "vi": "tạo file Tampermonkey .user.js (bản Hàn hoặc bản dịch)",
    },
    "help_ko_srt": {
        "zh": "韓文 SRT（時間軸來源）",
        "en": "Korean SRT (timeline source)",
        "vi": "SRT tiếng Hàn (nguồn trục thời gian)",
    },
    "help_zh_srt": {
        "zh": "翻譯好的 SRT（只換文字，段數須相等）",
        "en": "translated SRT (text only; segment count must match)",
        "vi": "SRT đã dịch (chỉ đổi chữ, số đoạn phải bằng nhau)",
    },
    "help_out_userjs": {
        "zh": "輸出 .user.js 路徑",
        "en": "output .user.js path",
        "vi": "đường dẫn file .user.js xuất ra",
    },
    "help_shift": {
        "zh": "時間軸提前秒數（補抽幀取樣誤差）",
        "en": "shift the timeline earlier by N seconds (sampling offset)",
        "vi": "kéo trục thời gian sớm lên N giây (bù sai số lấy mẫu)",
    },
    "help_update_url": {
        "zh": "發布網址，填入 @updateURL/@downloadURL",
        "en": "publish URL, filled into @updateURL/@downloadURL",
        "vi": "link phát hành, điền vào @updateURL/@downloadURL",
    },
    "help_oneclick": {
        "zh": "連結 → 韓文腳本全自動（有 zh.txt 再產中文版）",
        "en": "link -> Korean userscript, fully automatic (zh.txt adds the translated version)",
        "vi": "link -> script tiếng Hàn tự động hết (có zh.txt thì thêm bản dịch)",
    },
    "help_video_local": {
        "zh": "用本地影片檔，跳過下載",
        "en": "use a local video file, skip downloading",
        "vi": "dùng file video có sẵn trên máy, bỏ qua bước tải",
    },
    "help_duration_test": {
        "zh": "只處理前 N 秒（測試）",
        "en": "only process the first N seconds (testing)",
        "vi": "chỉ xử lý N giây đầu (để test)",
    },
    "help_verify": {
        "zh": "對齊檢查 + 段數 + 腳本語法",
        "en": "alignment check + segment counts + script syntax",
        "vi": "kiểm tra khớp đoạn + số đoạn + cú pháp script",
    },
    "help_script_path": {
        "zh": ".user.js 路徑", "en": ".user.js path",
        "vi": "đường dẫn file .user.js",
    },
    "help_doctor": {
        "zh": "檢查環境（python/.venv/ffmpeg/套件）",
        "en": "check the environment (python/.venv/ffmpeg/packages)",
        "vi": "kiểm tra môi trường (python/.venv/ffmpeg/gói thư viện)",
    },
    "help_root": {
        "zh": "專案根目錄（預設自動偵測）",
        "en": "project root (auto-detected by default)",
        "vi": "thư mục gốc dự án (mặc định tự nhận diện)",
    },
    "help_setup": {
        "zh": "自動補齊環境（.venv/pip/imageio-ffmpeg）",
        "en": "auto-fix the environment (.venv/pip/imageio-ffmpeg)",
        "vi": "tự bổ sung môi trường còn thiếu (.venv/pip/imageio-ffmpeg)",
    },
    "help_dry_run": {
        "zh": "只列出會做什麼，不真的安裝",
        "en": "only list what would happen, install nothing",
        "vi": "chỉ liệt kê sẽ làm gì, không cài thật",
    },
    "help_calibrate": {
        "zh": "抽一幀＋字幕帶框 overlay，校準新頻道帶位置",
        "en": "extract one frame + strip-box overlay to calibrate a new channel",
        "vi": "cắt một khung hình + vẽ khung dải phụ đề để canh vị trí cho kênh mới",
    },
    "help_calibrate_video": {
        "zh": "本地影片檔或 YouTube 連結",
        "en": "local video file or YouTube link",
        "vi": "file video trên máy hoặc link YouTube",
    },
    "help_at": {
        "zh": "抽第幾秒的幀", "en": "which second to grab the frame at",
        "vi": "cắt khung hình ở giây thứ mấy",
    },
    "help_out_dir": {
        "zh": "輸出資料夾", "en": "output folder", "vi": "thư mục xuất",
    },
    "help_height_dl": {
        "zh": "給連結時下載的畫質上限",
        "en": "quality cap when downloading from a link",
        "vi": "giới hạn chất lượng khi tải từ link",
    },
    "help_strips_draw": {
        "zh": "要畫的帶座標 kind:x,y,w,h;...（預設現行值）",
        "en": "strip boxes to draw kind:x,y,w,h;... (default: current values)",
        "vi": "tọa độ dải cần vẽ kind:x,y,w,h;... (mặc định giá trị hiện tại)",
    },
    "help_glossary": {
        "zh": "詞彙庫 list/search/apply",
        "en": "glossary list/search/apply",
        "vi": "từ điển list/search/apply",
    },
    "help_term": {
        "zh": "search 的詞", "en": "term to search", "vi": "từ cần tra",
    },
    "help_in_file": {
        "zh": "apply 輸入檔", "en": "apply input file", "vi": "file vào của apply",
    },
    "help_out_file": {
        "zh": "apply 輸出檔", "en": "apply output file", "vi": "file ra của apply",
    },
    "help_library": {
        "zh": "歷史庫：list/add/remove 之前做好的播放頁（library.json）",
        "en": "history library: list/add/remove finished player pages (library.json)",
        "vi": "thư viện lịch sử: list/add/remove trang phát đã làm (library.json)",
    },
    "help_library_key": {
        "zh": "remove 用的 video_id 或播放頁檔名",
        "en": "video_id or player filename to remove",
        "vi": "video_id hoặc tên file trang phát cần xoá",
    },
    "help_library_path": {
        "zh": "library.json 路徑（預設 work/library.json；add 預設播放頁同目錄）",
        "en": "library.json path (default work/library.json; add defaults beside the player)",
        "vi": "đường dẫn library.json (mặc định work/library.json; add mặc định cạnh trang phát)",
    },
    "library_empty": {"zh": "歷史庫是空的，還沒有做好的播放頁。",
                      "en": "history library is empty; no finished player pages yet.",
                      "vi": "thư viện lịch sử trống; chưa có trang phát nào."},
    "library_add_needs": {"zh": "library add 需要 --video-id 與 --player",
                          "en": "library add needs --video-id and --player",
                          "vi": "library add cần --video-id và --player"},
    "library_remove_needs": {"zh": "library remove 需要 video_id 或檔名",
                             "en": "library remove needs a video_id or filename",
                             "vi": "library remove cần video_id hoặc tên file"},
    "library_added": {"zh": "已登記進歷史庫：{title}",
                      "en": "registered in history library: {title}",
                      "vi": "đã ghi vào thư viện lịch sử: {title}"},
    "library_removed": {"zh": "已從歷史庫移除：{key}",
                        "en": "removed from history library: {key}",
                        "vi": "đã xoá khỏi thư viện lịch sử: {key}"},
    "library_not_found": {"zh": "歷史庫裡找不到：{key}",
                          "en": "not found in history library: {key}",
                          "vi": "không thấy trong thư viện lịch sử: {key}"},
    "help_tm": {
        "zh": "翻譯記憶 list/search/stats/ingest（work/tm.json）",
        "en": "translation memory list/search/stats/ingest (work/tm.json)",
        "vi": "bộ nhớ dịch list/search/stats/ingest (work/tm.json)",
    },
    "help_tm_path": {
        "zh": "tm.json 路徑（預設 work/tm.json）",
        "en": "tm.json path (default work/tm.json)",
        "vi": "đường dẫn tm.json (mặc định work/tm.json)",
    },
    "help_tm_source": {
        "zh": "ingest 來源標籤（影片 ID）",
        "en": "ingest source label (video id)",
        "vi": "nhãn nguồn ingest (id video)",
    },
    "help_no_tm": {
        "zh": "verify 通過時不要自動入翻譯記憶",
        "en": "do not auto-ingest into translation memory on verify pass",
        "vi": "không tự ghi vào bộ nhớ dịch khi verify đạt",
    },
    "tm_empty": {"zh": "翻譯記憶是空的，還沒有入庫的段落。",
                 "en": "translation memory is empty; nothing ingested yet.",
                 "vi": "bộ nhớ dịch trống; chưa có đoạn nào."},
    "tm_stats_msg": {
        "zh": "翻譯記憶 {entries} 條（來源：{sources}），累計入庫 {uses} 次",
        "en": "translation memory: {entries} entries (sources: {sources}), {uses} ingests total",
        "vi": "bộ nhớ dịch: {entries} mục (nguồn: {sources}), tổng {uses} lần ghi",
    },
    "tm_ingested_msg": {
        "zh": "翻譯記憶入庫：新增 {added}、更新 {updated}、略過 {skipped}，庫內共 {total} 條",
        "en": "TM ingest: {added} added, {updated} updated, {skipped} skipped, {total} entries total",
        "vi": "ghi bộ nhớ dịch: thêm {added}, cập nhật {updated}, bỏ qua {skipped}, tổng {total} mục",
    },
    "tm_ingest_needs": {
        "zh": "tm ingest 需要 --segments＋--texts 或 --ko-srt＋--zh-srt",
        "en": "tm ingest needs --segments+--texts or --ko-srt+--zh-srt",
        "vi": "tm ingest cần --segments+--texts hoặc --ko-srt+--zh-srt",
    },
    "tm_header": {
        "zh": "# 翻譯記憶 TM：命中 {hit}/{total} 段（完全命中 {exact} 段已填譯文標 [TM]，直接抄進譯文檔、不要重翻；相似 {fuzzy} 段附 [TM~%] 參考譯文，參考改寫）。\n",
        "en": "# Translation memory: {hit}/{total} segments hit ({exact} exact, prefilled and marked [TM] — copy as-is, do not retranslate; {fuzzy} fuzzy with [TM~%] reference translations to adapt).\n",
        "vi": "# Bộ nhớ dịch: trúng {hit}/{total} đoạn ({exact} đoạn trúng hẳn đã điền sẵn, đánh dấu [TM] — chép nguyên, đừng dịch lại; {fuzzy} đoạn gần giống kèm bản dịch tham khảo [TM~%] để sửa theo).\n",
    },
    "help_player": {
        "zh": "產自製播放頁 HTML（--serve 直接起伺服器）",
        "en": "build the standalone player page HTML (--serve starts the server too)",
        "vi": "tạo trang phát HTML riêng (--serve thì khởi động máy chủ luôn)",
    },
    "help_out_html": {
        "zh": "輸出 .html 路徑", "en": "output .html path",
        "vi": "đường dẫn file .html xuất ra",
    },
    "help_serve_flag": {
        "zh": "產完直接起本機伺服器並給 localhost 連結",
        "en": "after building, start the local server and print a localhost link",
        "vi": "tạo xong khởi động máy chủ tại máy và đưa link localhost",
    },
    "help_open_flag": {
        "zh": "順便開瀏覽器", "en": "also open the browser",
        "vi": "mở trình duyệt luôn",
    },
    "help_serve": {
        "zh": "本機伺服器掛載播放頁（防 file:// 錯誤 153）",
        "en": "serve the player page locally (avoids file:// error 153)",
        "vi": "chạy máy chủ tại máy cho trang phát (tránh lỗi 153 của file://)",
    },
    "help_serve_file": {
        "zh": "播放頁 .html 路徑", "en": "player page .html path",
        "vi": "đường dẫn file .html trang phát",
    },
    "help_port": {
        "zh": "起始 port，被占用自動往上找",
        "en": "starting port; walks up while occupied",
        "vi": "port bắt đầu, bị chiếm thì tự tăng dần tìm port trống",
    },
    # ------------------------------------------------------ cli messages
    "error_prefix": {"zh": "錯誤：{msg}", "en": "Error: {msg}",
                     "vi": "Lỗi: {msg}"},
    "problem_prefix": {"zh": "問題：{msg}", "en": "Problem: {msg}",
                       "vi": "Vấn đề: {msg}"},
    "missing_mark": {"zh": "缺 ", "en": "MISS", "vi": "THIẾU"},
    "bad_video_id": {
        "zh": "看不出 YouTube 影片 ID：{url}",
        "en": "cannot find a YouTube video ID in: {url}",
        "vi": "không nhận ra ID video YouTube trong: {url}",
    },
    "download_failed": {"zh": "下載失敗：{e}", "en": "download failed: {e}",
                        "vi": "tải thất bại: {e}"},
    "video_missing": {"zh": "影片檔不存在：{path}",
                      "en": "video file not found: {path}",
                      "vi": "không thấy file video: {path}"},
    "ocr_failed": {"zh": "OCR 失敗：{e}", "en": "OCR failed: {e}",
                   "vi": "OCR thất bại: {e}"},
    "segments_unreadable": {"zh": "讀不到 segments：{e}",
                            "en": "cannot read segments: {e}",
                            "vi": "không đọc được segments: {e}"},
    "align_failed_no_output": {
        "zh": "對齊檢查失敗，未產出：{e}",
        "en": "alignment check failed, nothing written: {e}",
        "vi": "kiểm tra khớp đoạn thất bại, chưa xuất file: {e}",
    },
    "ko_srt_empty": {
        "zh": "韓文 SRT 解析不到任何段落：{path}",
        "en": "no segments parsed from the Korean SRT: {path}",
        "vi": "không đọc được đoạn nào từ SRT tiếng Hàn: {path}",
    },
    "more": {"zh": "多", "en": "more", "vi": "thừa"},
    "less": {"zh": "少", "en": "fewer", "vi": "thiếu"},
    "srt_count_mismatch_mount": {
        "zh": "段數不符，未產生腳本：翻譯 SRT {zh} 段，原韓文 SRT {ko} 段，{dir} {diff} 段。請要求翻譯保留序號與段數後重跑。",
        "en": "segment count mismatch, no script written: translated SRT has {zh} segments, Korean SRT has {ko} ({diff} {dir}). Ask the translator to keep numbering and segment count, then rerun.",
        "vi": "lệch số đoạn, chưa tạo script: SRT bản dịch có {zh} đoạn, SRT tiếng Hàn có {ko} đoạn ({dir} {diff} đoạn). Hãy yêu cầu bản dịch giữ nguyên số thứ tự và số đoạn rồi chạy lại.",
    },
    "align_failed_no_script": {
        "zh": "對齊檢查失敗，未產生腳本：{e}",
        "en": "alignment check failed, no script written: {e}",
        "vi": "kiểm tra khớp đoạn thất bại, chưa tạo script: {e}",
    },
    "mount_needs": {
        "zh": "mount 需要 --segments 或 --ko-srt 其中之一",
        "en": "mount needs one of --segments or --ko-srt",
        "vi": "mount cần một trong hai: --segments hoặc --ko-srt",
    },
    "install_steps": {
        "zh": "安裝到 Tampermonkey：\n1. Chrome 先確認 Tampermonkey 已安裝，且 chrome://extensions 裡\n   Tampermonkey 詳細資料的「允許使用者指令碼」有打開。\n2. 把 .user.js 檔拖進 Chrome 視窗，Tampermonkey 會跳安裝頁，按「安裝」。\n   （或開 Tampermonkey 控制台 → 新增腳本 → 貼上檔案內容 → Cmd/Ctrl+S）\n3. 回 YouTube 影片頁重新整理，按播放，字幕會疊在燒錄字幕上方。",
        "en": "Install into Tampermonkey:\n1. In Chrome, make sure Tampermonkey is installed and 'Allow user scripts'\n   is on in its chrome://extensions details page.\n2. Drag the .user.js file into the Chrome window; Tampermonkey opens an\n   install page, click 'Install'. (Or open the Tampermonkey dashboard ->\n   add a new script -> paste the file contents -> Cmd/Ctrl+S)\n3. Back on the YouTube video page, refresh and press play; the subtitles\n   overlay above the burned-in ones.",
        "vi": "Cài vào Tampermonkey:\n1. Trong Chrome, kiểm tra Tampermonkey đã cài và mục 'Cho phép script\n   người dùng' đã bật trong trang chi tiết ở chrome://extensions.\n2. Kéo file .user.js vào cửa sổ Chrome, Tampermonkey sẽ mở trang cài đặt,\n   bấm 'Cài đặt'. (Hoặc mở bảng điều khiển Tampermonkey -> tạo script mới\n   -> dán nội dung file -> Cmd/Ctrl+S)\n3. Quay lại trang video YouTube, tải lại trang rồi bấm phát; phụ đề sẽ\n   hiện phía trên phụ đề cháy.",
    },
    "oneclick_ko_done": {
        "zh": "韓文版完成：{js} / {srt}（{n} 段，OCR {calls}/{frames} 幀，跳過 {skip}）",
        "en": "Korean version done: {js} / {srt} ({n} segments, OCR {calls}/{frames} frames, skipped {skip})",
        "vi": "Bản tiếng Hàn xong: {js} / {srt} ({n} đoạn, OCR {calls}/{frames} khung, bỏ qua {skip})",
    },
    "zh_align_failed": {
        "zh": "中文翻譯對齊檢查失敗，未產生中文版（韓文版已完成）：{e}",
        "en": "translated-text alignment check failed, translated version not written (Korean version is done): {e}",
        "vi": "kiểm tra khớp đoạn bản dịch thất bại, chưa tạo bản dịch (bản tiếng Hàn đã xong): {e}",
    },
    "zh_done": {"zh": "中文版完成：{path}",
                "en": "Translated version done: {path}",
                "vi": "Bản dịch xong: {path}"},
    "todo_header": {
        "zh": "# 待翻譯：專名（選手／英雄／隊名）已由 CLI 自動套用詞彙庫，不要逐詞查表；把每段剩下的韓文翻成中文，一段一行寫進 {name}（空行要保留、已套用的英文 ID／中文名原樣保留），再重跑 oneclick 就會產中文版。行尾 || 後是韓文原文（僅供對照，不要翻進去）。\n",
        "en": "# To translate: proper nouns (players/heroes/teams) are already applied from the glossary by the CLI — do not look terms up one by one. Translate the remaining Korean, one segment per line, into {name} (keep blank lines and keep applied IDs/names as-is), then rerun oneclick. Text after || is the Korean original, for reference only.\n",
        "vi": "# Cần dịch: tên riêng (tuyển thủ/tướng/đội) đã được CLI tự áp dụng từ bảng thuật ngữ — đừng tra từng từ. Dịch phần tiếng Hàn còn lại, mỗi đoạn một dòng, ghi vào {name} (giữ dòng trống và giữ nguyên ID/tên đã áp dụng), rồi chạy lại oneclick. Phần sau || là bản gốc tiếng Hàn, chỉ để đối chiếu.\n",
    },
    "todo_glossary": {
        "zh": "詞彙庫已自動套用專名 {n} 處（{lines} 段），翻譯不用查表",
        "en": "glossary proper nouns pre-applied: {n} replacements in {lines} segments; no lookup needed",
        "vi": "đã tự áp dụng tên riêng từ bảng thuật ngữ: {n} chỗ trong {lines} đoạn; không cần tra cứu",
    },
    "verify_leftover_proper": {
        "zh": "譯文仍留有未套用的專名：{terms}（應換成詞彙庫譯法）",
        "en": "translation still contains unapplied proper nouns: {terms}",
        "vi": "bản dịch vẫn còn tên riêng chưa áp dụng: {terms}",
    },
    "todo_pending": {
        "zh": "尚無翻譯檔，待翻清單：{path}（韓文版已可直接用）",
        "en": "no translation file yet; to-translate list: {path} (the Korean version already works)",
        "vi": "chưa có file bản dịch; danh sách cần dịch: {path} (bản tiếng Hàn dùng được ngay)",
    },
    "script_path": {"zh": "腳本路徑：{path}", "en": "script path: {path}",
                    "vi": "đường dẫn script: {path}"},
    "verify_count_mismatch": {
        "zh": "段數不符：翻譯 {zh} vs 韓文 {ko}",
        "en": "segment count mismatch: translated {zh} vs Korean {ko}",
        "vi": "lệch số đoạn: bản dịch {zh} so với tiếng Hàn {ko}",
    },
    "verify_no_metadata": {
        "zh": "腳本缺 Tampermonkey metadata（@match）",
        "en": "script is missing Tampermonkey metadata (@match)",
        "vi": "script thiếu metadata Tampermonkey (@match)",
    },
    "verify_syntax_error": {
        "zh": "腳本語法錯誤：{e}", "en": "script syntax error: {e}",
        "vi": "script lỗi cú pháp: {e}",
    },
    "verify_segments_not_json": {
        "zh": "腳本內 SEGMENTS 不是合法 JSON",
        "en": "SEGMENTS inside the script is not valid JSON",
        "vi": "SEGMENTS trong script không phải JSON hợp lệ",
    },
    "verify_no_local_guide": {
        "zh": "播放頁缺 file:// 引導卡（localGuide），雙擊開會撞錯誤 153 沒提示",
        "en": "player page is missing the file:// guide card (localGuide); double-clicking it hits error 153 with no hint",
        "vi": "trang phát thiếu thẻ hướng dẫn file:// (localGuide), nhấp đúp mở sẽ dính lỗi 153 mà không có gợi ý",
    },
    "verify_player_segments_not_json": {
        "zh": "播放頁內 SEGMENTS 不是合法 JSON",
        "en": "SEGMENTS inside the player page is not valid JSON",
        "vi": "SEGMENTS trong trang phát không phải JSON hợp lệ",
    },
    "verify_player_no_segments": {
        "zh": "播放頁內找不到 SEGMENTS",
        "en": "no SEGMENTS found inside the player page",
        "vi": "không tìm thấy SEGMENTS trong trang phát",
    },
    "verify_player_placeholder": {
        "zh": "placeholder VIDEO_ID（範例綁定）",
        "en": "placeholder VIDEO_ID (sample binding)",
        "vi": "VIDEO_ID giữ chỗ (gắn mẫu)",
    },
    "verify_needs": {
        "zh": "verify 需要至少一組：--segments+--texts、--ko-srt（可加 --zh-srt）、--script、或 --player",
        "en": "verify needs at least one of: --segments+--texts, --ko-srt (optionally --zh-srt), --script, or --player",
        "vi": "verify cần ít nhất một nhóm: --segments+--texts, --ko-srt (có thể thêm --zh-srt), --script, hoặc --player",
    },
    "setup_failed": {"zh": "setup 失敗：{e}", "en": "setup failed: {e}",
                     "vi": "setup thất bại: {e}"},
    "setup_still_missing": {
        "zh": "setup 跑完仍缺：{names}",
        "en": "setup finished but still missing: {names}",
        "vi": "setup chạy xong vẫn thiếu: {names}",
    },
    "setup_done": {"zh": "setup 完成：{actions}",
                   "en": "setup done: {actions}",
                   "vi": "setup xong: {actions}"},
    "setup_nothing": {"zh": "環境已齊，不用補",
                      "en": "environment already complete, nothing to fix",
                      "vi": "môi trường đã đủ, không cần bổ sung"},
    "calibrate_failed": {"zh": "calibrate 失敗：{e}",
                         "en": "calibrate failed: {e}",
                         "vi": "calibrate thất bại: {e}"},
    "calibrate_done": {
        "zh": "校準圖：{overlay}（原幀 {frame}，第 {at} 秒）\n{hint}",
        "en": "calibration overlay: {overlay} (original frame {frame}, at {at}s)\n{hint}",
        "vi": "hình canh khung: {overlay} (khung gốc {frame}, ở giây {at})\n{hint}",
    },
    "glossary_entries": {"zh": "{file}（{desc}）：{n} 條",
                         "en": "{file} ({desc}): {n} entries",
                         "vi": "{file} ({desc}): {n} mục"},
    "glossary_no_hits": {"zh": "查無「{term}」",
                         "en": "no matches for '{term}'",
                         "vi": "không tìm thấy '{term}'"},
    "glossary_applied": {"zh": "套用詞彙庫：{path}（換掉 {n} 處）",
                         "en": "glossary applied: {path} ({n} replacements)",
                         "vi": "đã áp từ điển: {path} (thay {n} chỗ)"},
    "glossary_needs": {"zh": "glossary 需要 list / search / apply",
                       "en": "glossary needs list / search / apply",
                       "vi": "glossary cần list / search / apply"},
    "player_count_mismatch": {
        "zh": "段數不符，未產生播放頁：翻譯 SRT {zh} 段，原韓文 SRT {ko} 段",
        "en": "segment count mismatch, no player page written: translated SRT has {zh} segments, Korean SRT has {ko}",
        "vi": "lệch số đoạn, chưa tạo trang phát: SRT bản dịch có {zh} đoạn, SRT tiếng Hàn có {ko} đoạn",
    },
    "player_needs": {
        "zh": "player 需要 --ko-srt+--zh-srt 或 --segments+--texts",
        "en": "player needs --ko-srt+--zh-srt or --segments+--texts",
        "vi": "player cần --ko-srt+--zh-srt hoặc --segments+--texts",
    },
    "player_failed": {"zh": "播放頁產生失敗：{e}",
                      "en": "player page build failed: {e}",
                      "vi": "tạo trang phát thất bại: {e}"},
    "player_done_serve": {
        "zh": "播放頁完成（{n} 段）：{path}\n本機伺服器已起，開這個連結看：{url}\n（不要直接雙擊開檔，file:// 會被 YouTube 擋、錯誤 153；Ctrl+C 停止伺服器）",
        "en": "player page done ({n} segments): {path}\nlocal server is up, open this link: {url}\n(do not double-click the file; file:// is blocked by YouTube, error 153; Ctrl+C stops the server)",
        "vi": "trang phát xong ({n} đoạn): {path}\nmáy chủ tại máy đã chạy, mở link này xem: {url}\n(đừng nhấp đúp mở file, file:// bị YouTube chặn, lỗi 153; Ctrl+C để dừng máy chủ)",
    },
    "serve_failed": {"zh": "serve 失敗：{e}", "en": "serve failed: {e}",
                     "vi": "serve thất bại: {e}"},
    "player_done": {
        "zh": "播放頁完成（{n} 段）：{path}\n交付方式：跑 cli.py serve {path} 起本機伺服器給使用者連結，不要叫他直接雙擊開檔（file:// 錯誤 153）",
        "en": "player page done ({n} segments): {path}\ndelivery: run cli.py serve {path} and give the user the localhost link; do not tell them to double-click the file (file:// error 153)",
        "vi": "trang phát xong ({n} đoạn): {path}\ncách giao: chạy cli.py serve {path} rồi đưa link localhost cho người dùng, đừng bảo họ nhấp đúp mở file (lỗi 153 của file://)",
    },
    "serve_ready": {
        "zh": "本機伺服器已起，開這個連結看播放頁：{url}\n（Ctrl+C 停止；只綁 127.0.0.1、只服務播放頁所在資料夾）",
        "en": "local server is up, open this link for the player page: {url}\n(Ctrl+C to stop; binds 127.0.0.1 only, serves only the player page folder)",
        "vi": "máy chủ tại máy đã chạy, mở link này xem trang phát: {url}\n(Ctrl+C để dừng; chỉ gắn 127.0.0.1, chỉ phục vụ thư mục chứa trang phát)",
    },
    "downloaded_msg": {
        "zh": "downloaded {path} ({mb} MB, <={height}p, prefer fps<=30, no audio, method={method})",
        "en": "downloaded {path} ({mb} MB, <={height}p, prefer fps<=30, no audio, method={method})",
        "vi": "đã tải {path} ({mb} MB, <={height}p, ưu tiên fps<=30, không tiếng, method={method})",
    },
    "ocr_done_msg": {
        "zh": "wrote {out}.segments.json ({n} segments); OCR {calls}/{frames} frames (skipped {skip}), workers={workers}, extract {extract}s, OCR {ocr}s, total {total}s",
        "en": "wrote {out}.segments.json ({n} segments); OCR {calls}/{frames} frames (skipped {skip}), workers={workers}, extract {extract}s, OCR {ocr}s, total {total}s",
        "vi": "đã ghi {out}.segments.json ({n} đoạn); OCR {calls}/{frames} khung (bỏ qua {skip}), workers={workers}, cắt khung {extract}s, OCR {ocr}s, tổng {total}s",
    },
    "srt_done_msg": {
        "zh": "wrote {paths} ({n} segments)",
        "en": "wrote {paths} ({n} segments)",
        "vi": "đã ghi {paths} ({n} đoạn)",
    },
    "mounted_msg": {
        "zh": "mounted ({sub_lang}): {paths} ({n} segments)",
        "en": "mounted ({sub_lang}): {paths} ({n} segments)",
        "vi": "đã gắn ({sub_lang}): {paths} ({n} đoạn)",
    },
    # ---------------------------------------------------------- doctor
    "fix_python": {
        "zh": "裝 Python 3.11+（Mac: brew install python@3.12；Windows: winget install Python.Python.3.12）",
        "en": "install Python 3.11+ (Mac: brew install python@3.12; Windows: winget install Python.Python.3.12)",
        "vi": "cài Python 3.11+ (Mac: brew install python@3.12; Windows: winget install Python.Python.3.12)",
    },
    "venv_missing": {"zh": ".venv 不存在", "en": ".venv does not exist",
                     "vi": "chưa có .venv"},
    "fix_venv": {
        "zh": "跑 cli.py setup（自動建 .venv 並裝套件）",
        "en": "run cli.py setup (creates .venv and installs packages)",
        "vi": "chạy cli.py setup (tự tạo .venv và cài gói thư viện)",
    },
    "ffmpeg_missing": {"zh": "找不到 ffmpeg", "en": "ffmpeg not found",
                       "vi": "không tìm thấy ffmpeg"},
    "fix_ffmpeg": {
        "zh": "跑 cli.py setup（沒系統 ffmpeg 會用 imageio-ffmpeg 內附的）",
        "en": "run cli.py setup (falls back to the imageio-ffmpeg bundled binary)",
        "vi": "chạy cli.py setup (không có ffmpeg hệ thống thì dùng bản đi kèm imageio-ffmpeg)",
    },
    "pkg_not_yet": {"zh": ".venv 不存在，還沒裝",
                    "en": ".venv does not exist, not installed yet",
                    "vi": "chưa có .venv, chưa cài"},
    "fix_setup": {"zh": "跑 cli.py setup", "en": "run cli.py setup",
                  "vi": "chạy cli.py setup"},
    "pkg_installed": {"zh": "已安裝", "en": "installed", "vi": "đã cài"},
    "pkg_missing": {"zh": "未安裝或 import 失敗",
                    "en": "not installed or import failed",
                    "vi": "chưa cài hoặc import thất bại"},
    "fix_pkg": {
        "zh": "跑 cli.py setup（pip install -r requirements.txt）",
        "en": "run cli.py setup (pip install -r requirements.txt)",
        "vi": "chạy cli.py setup (pip install -r requirements.txt)",
    },
    "plan_venv": {"zh": "建立 .venv", "en": "create .venv",
                  "vi": "tạo .venv"},
    "plan_ffmpeg": {
        "zh": "pip install imageio-ffmpeg 並把內附 ffmpeg 連結進 .venv/bin/ffmpeg（沒 Homebrew 的繞法）",
        "en": "pip install imageio-ffmpeg and link its bundled ffmpeg into .venv/bin/ffmpeg (the no-Homebrew workaround)",
        "vi": "pip install imageio-ffmpeg rồi liên kết ffmpeg đi kèm vào .venv/bin/ffmpeg (cách vòng khi không có Homebrew)",
    },
    "python_too_old": {
        "zh": "Python {ver} 太舊，需要 3.11+，這個 setup 補不了，請先裝新版 Python",
        "en": "Python {ver} is too old; 3.11+ is required and setup cannot fix that, please install a newer Python first",
        "vi": "Python {ver} quá cũ, cần 3.11+, setup không bổ sung được phần này, hãy cài Python mới hơn trước",
    },
    "prog_venv": {"zh": "建立 .venv …", "en": "creating .venv …",
                  "vi": "đang tạo .venv …"},
    "prog_ffmpeg_fallback": {
        "zh": "沒有系統 ffmpeg，改用 imageio-ffmpeg 內附 binary …",
        "en": "no system ffmpeg, using the imageio-ffmpeg bundled binary …",
        "vi": "không có ffmpeg hệ thống, chuyển sang binary đi kèm imageio-ffmpeg …",
    },
    "ffmpeg_binary_missing": {
        "zh": "imageio-ffmpeg 裝了但找不到內附 ffmpeg binary",
        "en": "imageio-ffmpeg is installed but its bundled ffmpeg binary was not found",
        "vi": "đã cài imageio-ffmpeg nhưng không tìm thấy binary ffmpeg đi kèm",
    },
    "action_ffmpeg_linked": {
        "zh": "imageio-ffmpeg 內附 ffmpeg 連結進 .venv/bin/ffmpeg",
        "en": "linked the imageio-ffmpeg bundled ffmpeg into .venv/bin/ffmpeg",
        "vi": "đã liên kết ffmpeg đi kèm imageio-ffmpeg vào .venv/bin/ffmpeg",
    },
    "ytdlp_found": {
        "zh": "已安裝（{path}），主線下載失敗時自動改用",
        "en": "installed ({path}); used automatically if the mainline download fails",
        "vi": "đã cài ({path}); tự dùng khi tải chính thất bại",
    },
    "ytdlp_missing_optional": {
        "zh": "未安裝（可選備案，不影響主線下載）",
        "en": "not installed (optional fallback; mainline download unaffected)",
        "vi": "chưa cài (phương án dự phòng tùy chọn; không ảnh hưởng tải chính)",
    },
    "fix_ytdlp_optional": {
        "zh": "可選：自己裝 yt-dlp（pip install yt-dlp 或 brew install yt-dlp），主線失敗時自動改用；setup 不會幫裝",
        "en": "optional: install yt-dlp yourself (pip install yt-dlp or brew install yt-dlp); used automatically if the mainline fails; setup will not install it",
        "vi": "tùy chọn: tự cài yt-dlp (pip install yt-dlp hoặc brew install yt-dlp); tự dùng khi tải chính thất bại; setup không cài hộ",
    },
    "browser_found": {
        "zh": "已找到系統瀏覽器（{path}），主線與 yt-dlp 都失敗時自動改用無頭瀏覽器攔串流",
        "en": "system browser found ({path}); headless-browser stream interception is used automatically if mainline and yt-dlp both fail",
        "vi": "đã thấy trình duyệt hệ thống ({path}); tự dùng trình duyệt headless chặn luồng khi tải chính và yt-dlp đều thất bại",
    },
    "browser_missing_optional": {
        "zh": "找不到系統 Chrome/Chromium（可選備案不可用，不影響主線下載）",
        "en": "no system Chrome/Chromium found (optional fallback unavailable; mainline download unaffected)",
        "vi": "không thấy Chrome/Chromium hệ thống (dự phòng tùy chọn không dùng được; không ảnh hưởng tải chính)",
    },
    "fix_browser_optional": {
        "zh": "可選：安裝 Chrome 或 Chromium（或設 HUSTLE_ORANGE_BROWSER 指到瀏覽器執行檔），主線與 yt-dlp 都失敗時自動改用",
        "en": "optional: install Chrome or Chromium (or set HUSTLE_ORANGE_BROWSER to the browser executable); used automatically if mainline and yt-dlp both fail",
        "vi": "tùy chọn: cài Chrome hoặc Chromium (hoặc đặt HUSTLE_ORANGE_BROWSER trỏ tới file trình duyệt); tự dùng khi tải chính và yt-dlp đều thất bại",
    },
    # ----------------------------------------------------------- serve
    "player_missing": {"zh": "播放頁檔案不存在：{path}",
                       "en": "player page file not found: {path}",
                       "vi": "không thấy file trang phát: {path}"},
    "ports_busy": {
        "zh": "port {lo}–{hi} 全被占用，換 --port 再試（最後錯誤：{err}）",
        "en": "ports {lo}-{hi} are all in use; try another --port (last error: {err})",
        "vi": "port {lo}–{hi} đều bị chiếm, đổi --port khác rồi thử lại (lỗi cuối: {err})",
    },
    "serve_stopped": {"zh": "[serve] 已停止", "en": "[serve] stopped",
                      "vi": "[serve] đã dừng"},
    # ------------------------------------------------------- calibrate
    "strips_format": {
        "zh": "--strips 格式錯誤（要 kind:x,y,w,h）：{part}",
        "en": "--strips format error (want kind:x,y,w,h): {part}",
        "vi": "--strips sai định dạng (cần kind:x,y,w,h): {part}",
    },
    "strips_range": {
        "zh": "--strips 座標超出畫面（相對比例 0–1）：{part}",
        "en": "--strips box is outside the frame (relative 0-1): {part}",
        "vi": "--strips tọa độ vượt khỏi khung hình (tỉ lệ tương đối 0–1): {part}",
    },
    "strips_empty": {"zh": "--strips 是空的", "en": "--strips is empty",
                     "vi": "--strips trống"},
    "calibrate_hint": {
        "zh": "看 overlay 圖：燒錄字幕要落在框內（橘=對話帶、綠=說明帶）。偏了就改座標，跑 ocr/oneclick 時加 --strips \"kind:x,y,w,h;...\"；帶太寬讀進背景字、太窄切掉長句兩端、太高把兩行一起讀會亂。",
        "en": "Look at the overlay: burned-in subtitles should sit inside the boxes (orange = dialogue strip, green = caption strip). If they are off, adjust the coordinates and pass --strips \"kind:x,y,w,h;...\" to ocr/oneclick; too wide reads background text, too narrow clips long lines, too tall merges two lines into a mess.",
        "vi": "Xem hình overlay: phụ đề cháy phải nằm trong khung (cam = dải thoại, xanh lá = dải chú thích). Lệch thì sửa tọa độ, khi chạy ocr/oneclick thêm --strips \"kind:x,y,w,h;...\"; dải quá rộng sẽ đọc cả chữ nền, quá hẹp cắt mất hai đầu câu dài, quá cao gộp hai dòng vào nhau gây loạn.",
    },
    # ------------------------------------------------- alignment (mount)
    "align_more": {
        "zh": "翻譯檔多了 {n} 行（常見原因：開頭或結尾多了空行）",
        "en": "translation file has {n} extra line(s) (usually a blank line at the head or tail)",
        "vi": "file bản dịch thừa {n} dòng (thường do thừa dòng trống ở đầu hoặc cuối)",
    },
    "align_less": {
        "zh": "翻譯檔少了 {n} 行（結尾的空行也要保留，一段一行）",
        "en": "translation file is missing {n} line(s) (keep trailing blank lines too, one segment per line)",
        "vi": "file bản dịch thiếu {n} dòng (dòng trống ở cuối cũng phải giữ, mỗi đoạn một dòng)",
    },
    "align_count": {
        "zh": "翻譯行數 {texts} != 段落數 {segments}，{hint}。請修正後再產生，避免整體錯位。",
        "en": "translation lines {texts} != segments {segments}: {hint}. Fix it before generating, or everything shifts.",
        "vi": "số dòng bản dịch {texts} != số đoạn {segments}: {hint}. Sửa xong hãy tạo lại, tránh lệch toàn bộ.",
    },
    "align_shifted": {
        "zh": "疑似翻譯整體錯位：真字幕段落沒有譯文 {blank}，雜訊段落卻有譯文 {noise}。多半是翻譯檔多/少了一行空白，請檢查這幾段前後。",
        "en": "translation looks shifted by one line: real subtitle segments {blank} have no translation while noise segments {noise} do. Usually one blank line too many or too few; check around those segments.",
        "vi": "bản dịch có vẻ lệch một dòng: đoạn phụ đề thật {blank} không có bản dịch mà đoạn nhiễu {noise} lại có. Thường do thừa/thiếu một dòng trống, hãy kiểm tra quanh các đoạn đó.",
    },
    "align_blank": {
        "zh": "以下段落有韓文但譯文是空的：{blank}（共 {n} 段）。補上譯文，或確認是故意留空後加 --allow-blank。",
        "en": "these segments have Korean text but a blank translation: {blank} ({n} total). Fill them in, or add --allow-blank if blank is intentional.",
        "vi": "các đoạn sau có tiếng Hàn nhưng bản dịch trống: {blank} (tổng {n} đoạn). Điền bản dịch vào, hoặc thêm --allow-blank nếu cố ý để trống.",
    },
    # -------------------------------------------------------- glossary
    "glossary_desc_0": {"zh": "英雄韓文名 → 中文名",
                        "en": "champion Korean name -> Chinese name",
                        "vi": "tên tướng tiếng Hàn -> tên tiếng Trung"},
    "glossary_desc_1": {"zh": "選手暱稱韓文 → 英文 ID",
                        "en": "player nickname Korean -> English ID",
                        "vi": "biệt danh tuyển thủ tiếng Hàn -> ID tiếng Anh"},
    "glossary_desc_2": {"zh": "選手本名韓文 → 中文名(ID)",
                        "en": "player real name Korean -> Chinese name (ID)",
                        "vi": "tên thật tuyển thủ tiếng Hàn -> tên tiếng Trung (ID)"},
    "glossary_desc_3": {"zh": "韓國日常用語 → 中文",
                        "en": "everyday Korean -> Chinese",
                        "vi": "tiếng Hàn đời thường -> tiếng Trung"},
    # -------------------------------------------------------- pipeline
    "pipe_frames": {
        "zh": "frames per strip: {n} (fps={fps}, extract {sec}s)",
        "en": "frames per strip: {n} (fps={fps}, extract {sec}s)",
        "vi": "khung mỗi dải: {n} (fps={fps}, cắt khung {sec}s)",
    },
    "pipe_trigger": {
        "zh": "OCR trigger: {read}/{total} frames read, {skipped} skipped ({ratio})",
        "en": "OCR trigger: {read}/{total} frames read, {skipped} skipped ({ratio})",
        "vi": "kích hoạt OCR: đọc {read}/{total} khung, bỏ qua {skipped} ({ratio})",
    },
    "pipe_done": {
        "zh": "OCR done: {n} reads, {workers} worker(s), {sec}s",
        "en": "OCR done: {n} reads, {workers} worker(s), {sec}s",
        "vi": "OCR xong: {n} lần đọc, {workers} worker, {sec}s",
    },
    "pipe_segments": {"zh": "segments: {n}", "en": "segments: {n}",
                      "vi": "số đoạn: {n}"},
}
