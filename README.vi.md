<p align="center"><a href="README.md">繁體中文</a> | <a href="README.en.md">English</a> | <strong>Tiếng Việt</strong></p>

<p align="center">
  <img src="icon/hustle-orange-128.png" width="128" alt="趕橘 Hustle Orange">
</p>

<h1 align="center">趕橘 Hustle Orange</h1>

<p align="center"><strong>v2.1</strong> (2026-12-24)</p>

<p align="center">
  <strong>Ra trước cả phụ đề.</strong><br>
  Đọc phụ đề tiếng Hàn cháy cứng trong video YouTube, dịch sang tiếng Trung phồn thể, rồi gắn lại vào trình phát.
</p>

<p align="center">
  <img src="github-intro.vi.webp" width="960" alt="Hoạt hình giới thiệu Hustle Orange: gửi link YouTube, đọc phụ đề tiếng Hàn cháy cứng, dịch và căn chỉnh, rồi gắn lại vào trình phát">
</p>

---

> **v2.1**: trình tải nay là mô-đun Innertube tự viết (chỉ dùng thư viện chuẩn) làm đường chính, không phụ thuộc công cụ tải bên thứ ba; đường chính thất bại thì tự đi chuỗi dự phòng (xem "Chuỗi dự phòng tải xuống" bên dưới). Phần còn lại giống v1.
> Đã nối vào sổ đăng ký mô hình trắng VERI (candidate; xem `veri-manifest.json` và `veri-canvas.html`; trình phát tham chiếu `fx:subtitle-editorial-player`).

Khi phụ đề chính thức chưa có, chỉ có CC tự động, thì phụ đề tiếng Hàn cháy cứng trên hình thật ra là bản gốc do người dựng video viết sẵn — đọc cái đó chuẩn hơn đọc nhận diện tự động nhiều.

Hustle Orange chạy offline một lượt qua video: tải xuống → trích khung hình, cắt dải phụ đề → OCR tiếng Hàn ngay trên máy → gộp thành các đoạn có mốc thời gian → dịch → xuất ra script Tampermonkey hoặc trang phát tự làm. **Không cần Live, không cần tải video lên đâu, không cần chờ phụ đề chính thức.**

**Mới tới lần đầu thì xem [開始這裡.vi.md](開始這裡.vi.md) trước**, ba đường, cứ chọn một.

## 🆕 Cài lần đầu: làm theo thứ tự này

Chưa cài bao giờ cũng không sao — cứ đi qua sáu bước này trước:

1. **Tải về**: mở https://github.com/NULLNODE8/HUSTLE-ORANGE , bấm nút xanh **Code** → **Download ZIP**.
2. **Giải nén**: giải nén ZIP thành thư mục (ví dụ `hustle-orange`), đừng mở file ngay trong file nén.
3. **Mở đúng chương trình**: **Mac** mở **Gemini** (gắn được thư mục); **Windows** mở **Antigravity IDE** (https://antigravity.google/download — chọn bản IDE). ⚠️ **Windows đừng mở app Gemini — nó không có chế độ tác vụ theo thư mục, không dùng được.**
4. **Mở thư mục, dán bản nhiệm vụ**: Open Folder chọn thư mục vừa giải nén, gõ "bắt đầu", hoặc dán toàn bộ [ANTIGRAVITY-任務書.vi.md](ANTIGRAVITY-任務書.vi.md), rồi gửi link YouTube cho nó.
5. **Lần đầu nhiều hộp đồng ý là bình thường**: lần đầu sẽ cài Python, dựng môi trường, tải mô hình OCR, mỗi bước đều hỏi đồng ý — liếc qua, là cài đặt trong dự án thì bấm cho phép. Lần đầu là đau nhất, sau đó mọi thứ đã có sẵn, dán link là chạy.
6. **Hiệu ứng mặc định tắt trên Windows**: trang phát trên Windows mở lần đầu sẽ tắt hiệu ứng chuyển động (chống rung) — không phải lỗi. Muốn bật thì bấm nút **Bật/tắt hiệu ứng** trên thanh công cụ, lựa chọn sẽ được lưu. Mac mặc định bật.

## Windows: dùng Antigravity IDE, đừng dùng app Gemini

> ⚠️ **Gemini trên Windows không có Chế độ tác vụ gắn thư mục — không dùng được.** App Gemini bản Windows không mở được thư mục dự án và không chạy được CLI; trên Windows hãy mở Antigravity IDE (lựa chọn đầu tiên) hoặc Muse.

Nói rõ trước: **app Gemini bản Windows không có tính năng gắn thư mục, không chạy được CLI, dán bản giao việc vào cũng vô ích — đừng dùng nó.** App Gemini bản Mac gắn được thư mục, nên trên Mac cứ dùng Gemini như cũ.

- Đường đi trên Windows: tải bản **Antigravity IDE** ở https://antigravity.google/download (chọn bản IDE, đừng chọn app chỉ để trò chuyện), đăng nhập cùng tài khoản Google, cùng hạn mức. Bản miễn phí đã có Chế độ tác vụ; trả phí chỉ khác hạn mức và mô hình, không cần trả trước.
- Phương án thay thế nếu không muốn dùng Antigravity IDE: mở **Muse** (tải bản Windows tại https://claude.ai/download), mở thư mục Hustle Orange và dán [MUSE-任務書.vi.md](MUSE-任務書.vi.md); lựa chọn đầu tiên vẫn là Antigravity IDE (bản miễn phí đã có chế độ tác vụ).
- Hoặc dùng **ChatGPT (Codex)**: tải app ChatGPT tại https://chatgpt.com/download (Windows qua Microsoft Store), đăng nhập, chọn **Codex** ở thanh bên, mở thư mục Hustle Orange (chế độ Local) và dán [CHATGPT-任務書.vi.md](CHATGPT-任務書.vi.md); chat ChatGPT thường không mở được thư mục — đừng dùng. Hạn mức bản miễn phí theo thông báo của OpenAI (chưa đo thực tế).
- Mở dự án: **File → Open Folder**, chọn thư mục Hustle Orange đã giải nén, gõ "Bắt đầu", hoặc dán toàn bộ [ANTIGRAVITY-任務書.vi.md](ANTIGRAVITY-任務書.vi.md).
- Không nhận thư mục (agent nói không tìm thấy workspace): mở PowerShell trong thư mục Hustle Orange, gõ `git init`, khởi động lại Antigravity IDE rồi Open Folder lại; vẫn không được thì bật **Agent → Non-Workspace File Access** trong cài đặt. Chưa có Git thì cài Git for Windows trước (git-scm.com, bấm Next suốt).
- Quá nhiều hộp thoại đồng ý: đổi cài đặt sang tự động phê duyệt / chế độ sandbox để chạy CLI không hỏi liên tục; việc lớn như xóa file hay truy cập mạng nó vẫn hỏi.
- Lấy file / cập nhật: chỉ tải về thì mở https://github.com/NULLNODE8/HUSTLE-ORANGE , bấm nút **Code** màu xanh → **Download ZIP**, giải nén là dùng được. Muốn đồng bộ cập nhật: dán `git clone https://github.com/NULLNODE8/HUSTLE-ORANGE.git` vào PowerShell; sau đó cập nhật chỉ cần vào thư mục gõ `git pull`. Muốn đẩy bản cập nhật của mình lên: `git add .`, `git commit -m "update"`, `git push`; lần push đầu tiên sẽ bật trình duyệt đăng nhập GitHub, đăng nhập một lần là xong.

### 🔕 Đánh dấu: hiệu ứng chuyển động của trang phát mặc định tắt trên Windows (chống rung)

> **Trên Windows, trang phát mở lần đầu sẽ tắt hiệu ứng chuyển động — đây là cố ý, không phải lỗi.** Hoạt ảnh đổi câu phụ đề từng bị rung liên tục trên Windows nên mặc định tắt để hình ổn định. Muốn bật: bấm nút **Bật/tắt hiệu ứng** trên thanh công cụ của trang phát; lựa chọn được lưu trong trình duyệt (tùy chọn IndexedDB), tải lại trang hay mở lại trình duyệt vẫn nhớ. **Mac mặc định bật**, không cần chỉnh. Lỗi rung đã sửa: hoạt ảnh đổi câu chỉ phát một lần khi đoạn chính thật sự chuyển, màn hình tĩnh không có hoạt ảnh nào.

## Hai cách dùng

### Tôi chỉ muốn xem có phụ đề (người xem)

Không cần chạy chương trình nào hết. Người làm phụ đề sẽ đưa bạn một file `.user.js`:

1. Cài tiện ích [Tampermonkey](https://www.tampermonkey.net/) cho Chrome
2. Mở `chrome://extensions` → Tampermonkey "Chi tiết" → bật "**Cho phép script người dùng**" (thiếu bước này script trông như đã bật mà chẳng chạy, đây là chỗ dễ kẹt nhất)
3. Kéo file `.user.js` vào cửa sổ Chrome, trang cài đặt hiện ra thì bấm "Cài đặt"
4. Mở video, tải lại trang, bấm phát — phụ đề tiếng Trung hiện ra, tạm dừng hay kéo tua đều tự đồng bộ

Không muốn cài tiện ích thì mở **trang phát** người làm đưa cũng được: một file HTML duy nhất, tiếng Trung hiện ở thanh phụ đề dưới video, kèm bản ghi phụ đề bấm vào câu nào nhảy tới câu đó. Nhớ đừng nhấp đúp mở file trực tiếp (file:// sẽ bị YouTube chặn, lỗi 153) — quăng file cho AI của bạn, bảo nó chạy `cli.py serve` để dựng server nội bộ rồi đưa link cho bạn; trang phát cũng tự phát hiện và hiện thẻ hướng dẫn.

### Tôi muốn làm phụ đề (người làm)

**Nhàn nhất: giao cho AI chạy.** Trước hết chuyển Gemini / Antigravity sang Chế độ tác vụ (chế độ chạy được lệnh và đọc/ghi file; chế độ chat thường / nhanh chỉ trả lời bằng chữ, không chạy được CLI). Mở thư mục này trong Antigravity (hoặc công cụ tương tự), gõ "開始" (bắt đầu), rồi gửi link YouTube cho nó (không gửi nó sẽ tự hỏi, nó đọc lại tiêu đề xác nhận rồi mới chạy). Nó tự đọc bản nhiệm vụ, kiểm tra môi trường, bổ sung công cụ còn thiếu, chạy pipeline và dịch luôn. Bạn chỉ cần gửi link, trả lời bằng cách chọn, và bấm Cho phép.

**Tự chạy:**

```bash
# Yêu cầu: Python 3.11+ (còn lại CLI tự bổ sung)
python3 app/cli.py setup --json     # tạo .venv, cài gói, bổ sung ffmpeg
python3 app/cli.py doctor --json    # kiểm tra lại môi trường

# Dán link, một cú nhấp ra script tiếng Hàn + SRT
.venv/bin/python app/cli.py oneclick https://youtu.be/VIDEO_ID --json
```

Model OCR (khoảng 13 MB) lần chạy đầu tự tải về, sau đó chạy offline được. Lệnh cho Windows xem [bản hướng dẫn chi tiết](詳細說明.vi.md) (chưa kiểm chứng).

## Dịch sang tiếng Trung

`oneclick` ra bản tiếng Hàn trước, tiếng Trung chọn một trong ba đường:

| Đường | Cách làm |
|---|---|
| **A. Gemini dịch SRT** (mượt nhất) | Dán file `.todo.txt` từ oneclick cho Gemini (tên riêng đã tự áp dụng từ bảng thuật ngữ, khỏi tra), giữ số thứ tự và mốc thời gian, chỉ dịch phần tiếng Hàn còn lại. Dịch xong dùng `cli.py mount --ko-srt --zh-srt` nhập vào để ra script tiếng Trung, số đoạn lệch là nó chặn lại và báo lệch mấy đoạn |
| **B. File dịch** | Viết bản dịch mỗi đoạn một dòng vào `.zh.txt`, chạy lại oneclick; kiểm tra căn chỉnh sẽ chặn lệch toàn cục |
| **C. Dịch nội bộ trên Mac** | SubTranslate trong `mac/` (Apple Translation), chưa kiểm chứng |

Bảng thuật ngữ nằm ở `glossary/` (767 mục): tên tướng, biệt danh và tên thật tuyển thủ LCK, từ tiếng Hàn hằng ngày. CLI tự áp dụng tên riêng khi tạo `.todo.txt`, dịch không cần tra từng từ; `verify` kiểm tra chỗ sót. `GEMINI.md` ở thư mục gốc giúp Gemini tự đọc quy tắc và bảng tên thường gặp.

Bộ nhớ dịch nằm ở `work/tm.json`: các cặp đoạn Hàn→Trung đã verify đạt tự ghi vào; file `.todo.txt` lần sau điền sẵn đoạn trúng hẳn, đánh dấu `[TM]` (không dịch lại, `.zh.draft.txt` đã điền sẵn) và kèm bản dịch tham khảo `[TM~%]` cho câu gần giống. Thống kê trúng ở đầu file; quản lý bằng `cli.py tm list|search|stats|ingest`.

## Cách hoạt động

```
Link YouTube
  → trình tải tự viết tải 480p chỉ hình (chỉ lấy mẫu 2fps, không cần âm thanh và 60fps)
  → ffmpeg mỗi 0.5 giây trích một khung hình, cắt hai dải phụ đề (dải hội thoại / dải [ghi chú trong ngoặc])
  → OCR tiếng Hàn trên máy (RapidOCR PP-OCRv5, chỉ nhận diện không dò tìm; khung hình không đổi thì bỏ qua)
  → chữ giống nhau gộp thành đoạn thời gian (bỏ phiếu nhiều khung hình để rửa lỗi đọc sai)
  → dịch (kiểm tra căn chỉnh gác cổng)
  → script Tampermonkey / SRT / ASS / trang phát
```

Kiểm thử tự động: 46 bài đều đạt; bảng thuật ngữ: 767 mục.

Đo thực tế (180 giây đầu của video mẫu, CPU máy thường): tổng thời gian khoảng 177 giây, cơ chế kích hoạt OCR bỏ qua 34% khung hình; độ giống nhau của chữ theo đoạn giữa 480p và 720p là 0.92, kênh phụ đề nhỏ thì chuyển 720p.

Chuỗi dự phòng tải xuống (đường chính thỉnh thoảng bị HTTP 403 ở luồng — đo thực tế 5 lượt thành công 3 — nên mới thêm dự phòng): 1) Innertube tự viết (đường chính) → 2) yt-dlp (chỉ dùng khi máy đã cài sẵn; gọi như công cụ ngoài, không import, không tự cài, không nằm trong requirements; điều kiện định dạng như đường chính: ≤480p, ưu tiên fps≤30, chỉ hình, mp4) → 3) trình duyệt headless + ffmpeg (mở trang YouTube, chặn các URL luồng googlevideo mà chính trình phát yêu cầu, tải xuống rồi remux thành mp4; engine là Chromium/Chrome của hệ thống, lớp điều khiển là client CDP tự viết — không phụ thuộc Playwright/Puppeteer; máy không có trình duyệt thì dự phòng này không dùng được). `doctor` cho biết từng dự phòng có hay không; thiếu dự phòng không chặn đường chính. Thành công thì trường `method` trong `--json` nói rõ đã dùng cách nào; thất bại hết thì lỗi và `attempts` nêu lý do từng cách.

So sánh tốc độ tải (2026-12-24, cùng một video 25 phút, ≤480p/30fps chỉ hình, cùng mạng): vòng 1 trung vị cả hai đều 82 giây (v1 0.93 MB/s, v2 1.02 MB/s); vòng 2 chạy 5 lượt xen kẽ ngẫu nhiên mỗi bên, thất bại ghi nguyên trạng:

| Vòng 2 | Thành công | Trung vị | Trung bình | Tốc độ trung vị |
|---|---|---|---|---|
| v1 yt-dlp (76.0 MB AV1) | 3/5 | 51.3 giây | 47.6 giây | 1.48 MB/s |
| v2 tự viết (83.5 MB VP9) | 3/5 | 46.8 giây | 46.0 giây | 1.79 MB/s |

Tỷ lệ thành công như nhau, chênh lệch tốc độ trong sai số dao động mạng — không phân thắng bại; thất bại chủ yếu do YouTube trả 403 từng lúc. Vì vậy v2 thêm chuỗi dự phòng để biến tỷ lệ thành công của một cách thành của cả chuỗi.

Mọi bước gom trong một CLI duy nhất (`doctor` / `setup` / `calibrate` / `download` / `ocr` / `srt` / `glossary` / `mount` / `player` / `serve` / `oneclick` / `verify` / `tm` / `library`), lệnh nào cũng hỗ trợ `--json`, thành công exit 0, thất bại nói rõ lý do. Bước thủ công duy nhất là cài Tampermonkey (thao tác trình duyệt) và chính việc dịch.

## Cấu trúc dự án

```
app/          pipeline và CLI (tải xuống, OCR, gộp đoạn, gắn phụ đề, bộ sinh trang phát)
mac/          bản Mac gốc (Vision OCR + Apple Translation, chưa kiểm chứng)
glossary/     bảng thuật ngữ (tướng, tuyển thủ, từ hằng ngày)
skill/        gói kỹ năng cho AI thao tác
icon/         icon quả cam đang chạy (màu chủ đạo #E89341 lấy mẫu từ icon)
*-任務書.md   bản nhiệm vụ đầy đủ để dán cho Gemini / Grok / Muse
*-教學.html   hướng dẫn có hình (mở bằng trình duyệt)
github-intro.html        hoạt hình giới thiệu (một file, mở trình duyệt là phát)
github-intro.webp        hoạt hình giới thiệu WebP (bản ở đầu trang GitHub)
github-intro-scenes.json bản gốc lời thoại hoạt hình giới thiệu (sửa lời ở đây)
index.html   trang phát mẫu (video giữ chỗ + phụ đề mẫu, để xem giao diện; video thật dùng cli.py player sinh)
```

## Thư viện lịch sử

Mỗi trang phát tạo bằng `cli.py player` sẽ tự ghi vào `library.json` cùng thư mục với trang phát (video, tiêu đề, ngày, số đoạn, ảnh bìa). Hàng "歷史作品" (Lịch sử) ở trên cùng của trình phát liệt kê các trang đã làm; bấm một mục để chuyển qua, trang hiện tại được đánh dấu. Phụ đề nhập trong trình duyệt và cài đặt trình phát (chế độ hiển thị, phông chữ, độ sáng phụ đề, cỡ chữ, xem tập trung) được lưu trong IndexedDB của trình duyệt, giữ nguyên khi tải lại và mở lại trình duyệt. Quản lý thủ công: `cli.py library list|add|remove`. File lịch sử hỏng hoặc không có thì bảng hiện trạng thái trống, không ảnh hưởng phát.

## Hạn chế đã biết

- Vị trí dải phụ đề chỉnh theo phụ đề cháy cứng của kênh mẫu, đổi kênh phải hiệu chuẩn lại vị trí dải
- Khoảng trắng tiếng Hàn thỉnh thoảng dính nhau, tên người nói thỉnh thoảng đọc sai, nhờ bỏ phiếu nhiều khung hình và dịch thuật sửa lại
- Dịch chưa tự động hoàn toàn: tiếng Trung phải đi một trong ba đường trên
- Livestream không được — phải chờ video lên sóng tải được; bù lại mốc thời gian tính chuẩn, chạy lại được
- App Gemini bản Windows không gắn được thư mục (đã kiểm chứng 2026-12-24); trên Windows hãy dùng Antigravity IDE. Đường IDE và bản Mac gốc chưa kiểm chứng đầy đủ


## Giấy phép

Giấy phép MIT — xem [LICENSE](LICENSE). Tự do dùng, sửa, phát tán và dùng thương mại, chỉ cần giữ thông báo bản quyền.
