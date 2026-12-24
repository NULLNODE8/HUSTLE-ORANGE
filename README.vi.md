<p align="center">[繁體中文](README.md) | [English](README.en.md) | **Tiếng Việt**</p>

<p align="center">
  <img src="icon/hustle-orange-128.png" width="128" alt="趕橘 Hustle Orange">
</p>

<h1 align="center">趕橘 Hustle Orange</h1>

<p align="center">
  <strong>Ra trước cả phụ đề.</strong><br>
  Đọc phụ đề tiếng Hàn cháy cứng trong video YouTube, dịch sang tiếng Trung phồn thể, rồi gắn lại vào trình phát.
</p>

<p align="center">
  <img src="github-intro.vi.webp" width="960" alt="Hoạt hình giới thiệu Hustle Orange: gửi link YouTube, đọc phụ đề tiếng Hàn cháy cứng, dịch và căn chỉnh, rồi gắn lại vào trình phát">
</p>

---

Khi phụ đề chính thức chưa có, chỉ có CC tự động, thì phụ đề tiếng Hàn cháy cứng trên hình thật ra là bản gốc do người dựng video viết sẵn — đọc cái đó chuẩn hơn đọc nhận diện tự động nhiều.

Hustle Orange chạy offline một lượt qua video: tải xuống → trích khung hình, cắt dải phụ đề → OCR tiếng Hàn ngay trên máy → gộp thành các đoạn có mốc thời gian → dịch → xuất ra script Tampermonkey hoặc trang phát tự làm. **Không cần Live, không cần tải video lên đâu, không cần chờ phụ đề chính thức.**

**Mới tới lần đầu thì xem [開始這裡.vi.md](開始這裡.vi.md) trước**, ba đường, cứ chọn một.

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
| **A. Gemini dịch SRT** (mượt nhất) | Dán nguyên file `.ko.srt` cho Gemini, giữ nguyên số thứ tự và mốc thời gian, chỉ dịch chữ; tên tuyển thủ tra bằng `cli.py glossary search`. Dịch xong dùng `cli.py mount --ko-srt --zh-srt` nhập vào để ra script tiếng Trung, số đoạn lệch là nó chặn lại và báo lệch mấy đoạn |
| **B. File dịch** | Viết bản dịch mỗi đoạn một dòng vào `.zh.txt`, chạy lại oneclick; kiểm tra căn chỉnh sẽ chặn lệch toàn cục |
| **C. Dịch nội bộ trên Mac** | SubTranslate trong `mac/` (Apple Translation), chưa kiểm chứng |

Bảng thuật ngữ nằm ở `glossary/`: tên tướng Liên Minh Huyền Thoại, biệt danh và tên thật tuyển thủ LCK, từ ngữ tiếng Hàn hằng ngày. Dùng `cli.py glossary list|search|apply` để tra và áp dụng, tên mới không bị dịch lệch.

## Cách hoạt động

```
Link YouTube
  → yt-dlp tải 480p chỉ hình (chỉ lấy mẫu 2fps, không cần âm thanh và 60fps)
  → ffmpeg mỗi 0.5 giây trích một khung hình, cắt hai dải phụ đề (dải hội thoại / dải [ghi chú trong ngoặc])
  → OCR tiếng Hàn trên máy (RapidOCR PP-OCRv5, chỉ nhận diện không dò tìm; khung hình không đổi thì bỏ qua)
  → chữ giống nhau gộp thành đoạn thời gian (bỏ phiếu nhiều khung hình để rửa lỗi đọc sai)
  → dịch (kiểm tra căn chỉnh gác cổng)
  → script Tampermonkey / SRT / ASS / trang phát
```

Đo thực tế (180 giây đầu của video mẫu, CPU máy thường): tổng thời gian khoảng 177 giây, cơ chế kích hoạt OCR bỏ qua 34% khung hình; độ giống nhau của chữ theo đoạn giữa 480p và 720p là 0.92, kênh phụ đề nhỏ thì chuyển 720p.

Mọi bước gom trong một CLI duy nhất (`doctor` / `setup` / `calibrate` / `download` / `ocr` / `srt` / `glossary` / `mount` / `player` / `serve` / `oneclick` / `verify`), lệnh nào cũng hỗ trợ `--json`, thành công exit 0, thất bại nói rõ lý do. Bước thủ công duy nhất là cài Tampermonkey (thao tác trình duyệt) và chính việc dịch.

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

## Hạn chế đã biết

- Vị trí dải phụ đề chỉnh theo phụ đề cháy cứng của kênh mẫu, đổi kênh phải hiệu chuẩn lại vị trí dải
- Khoảng trắng tiếng Hàn thỉnh thoảng dính nhau, tên người nói thỉnh thoảng đọc sai, nhờ bỏ phiếu nhiều khung hình và dịch thuật sửa lại
- Dịch chưa tự động hoàn toàn: tiếng Trung phải đi một trong ba đường trên
- Livestream không được — phải chờ video lên sóng tải được; bù lại mốc thời gian tính chuẩn, chạy lại được
- Bản Mac gốc và quy trình Windows chưa kiểm chứng


## Giấy phép

Chưa chốt bản cuối. Trước khi phát tán hoặc dùng thương mại xin xác nhận trước.
