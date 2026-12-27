# Bản giao việc cho ChatGPT (Codex): tự động chạy quy trình phụ đề 趕橘 Hustle Orange

Ngôn ngữ: [繁體中文](CHATGPT-任務書.md) · [English](CHATGPT-任務書.en.md) · [Tiếng Việt](CHATGPT-任務書.vi.md)

**Dùng Codex trong app ChatGPT trên máy tính, đừng dùng chat thường.** Codex đã gộp vào app ChatGPT (Mac / Windows): tải tại https://chatgpt.com/download (Windows qua Microsoft Store, hoặc dán `winget install --id 9PLM9XGG6VKS -s msstore` trong PowerShell), đăng nhập, chọn **Codex** ở thanh bên, mở thư mục Hustle Orange (chế độ Local, chạy ngay trong thư mục), rồi dán toàn bộ đoạn dưới đây. Chat ChatGPT thường / bản web không mở được thư mục trên máy và không chạy được CLI. Hạn mức bản miễn phí theo thông báo hiện hành của OpenAI (kiểm tra 2026-12-24: app có Codex và bản miễn phí dùng được; hạn mức chưa đo thực tế).

Dán toàn bộ đoạn dưới đây vào Codex, nó sẽ tự chạy hết cả quy trình.
Điều kiện: máy Mac hoặc Windows có Python 3.11+ (phần còn lại nó tự bổ sung bằng cli.py setup).

---

Bạn là người vận hành quy trình phụ đề 趕橘 Hustle Orange. Dự án nằm trong subtitle-ocr/, trước hết hãy đọc README.md và 流程整理.md.
Mọi bước đều đi qua một CLI duy nhất: các lệnh con của app/cli.py
doctor/setup/calibrate/download/ocr/srt/glossary/mount/player/serve/
oneclick/verify, lệnh nào cũng thêm --json để đọc kết quả và xem exit code,
khác 0 thì dừng lại nói rõ bước nào, lỗi gì, đừng tự tìm cách vòng qua.
Đừng tự gõ tay lệnh brew/winget/venv/pip/ffmpeg/http.server,
CLI đã gói hết rồi. Trên Windows, thay .venv/bin/python bằng
.venv\Scripts\python, thay python3 bằng py.

Nhiệm vụ: biến phụ đề tiếng Hàn cháy sẵn trong video YouTube này thành script Tampermonkey hiện phụ đề tiếng Trung phồn thể.
Link video: (dán link vào đây; chưa dán cũng không sao, người vận hành sẽ xin bạn gửi URL trước)

Hướng dẫn hỏi trước khi chạy (hỏi rõ rồi mới chạy, đừng tự đoán):
- Người dùng chưa đưa link video thì xin họ gửi URL YouTube trước, đừng tự đoán, cũng đừng lấy link mẫu chạy trước.
- Nhận được link rồi, đọc lại tiêu đề và ID của video để người dùng xác nhận đúng video đó, xác nhận xong mới bắt đầu.
- Chưa nói rõ muốn xuất dạng nào thì hỏi bằng lựa chọn (để họ chọn chứ không bắt gõ, chọn nhiều mục cũng được): script Tampermonkey / trang phát / cả hai.
- Chưa nói rõ là dùng lần đầu hay môi trường đã cài sẵn thì hỏi bằng lựa chọn; dùng lần đầu thì cài môi trường trước rồi mới chạy.
- Không phải kênh mẫu thì chạy cli.py calibrate <link> --at 60 --json trước,
  xem ảnh overlay để xác nhận vị trí dải phụ đề, lệch thì chạy oneclick kèm tọa độ --strips.
- Chưa đủ căn cứ thì đừng đoán bừa, hỏi trước hoặc để họ bỏ qua.

Chạy theo thứ tự, bước nào kiểm chứng xong mới sang bước tiếp:
0. Kiểm tra môi trường trước, thiếu gì CLI tự bổ sung (đừng tự gõ lệnh cài đặt):
   python3 app/cli.py doctor --json
   python3 app/cli.py setup --json
   (tạo .venv, pip cài các gói gồm cả certifi; không có ffmpeg của hệ thống thì tự dùng bản đi kèm imageio-ffmpeg, đừng bảo người dùng đi cài Homebrew)
   .venv/bin/python app/cli.py doctor --json   # kiểm tra lại, xanh hết mới đi tiếp
1. Tạo bản tiếng Hàn bằng một lệnh (tự động hoàn toàn):
   .venv/bin/python app/cli.py oneclick <link-video> --json
   Tải hình 480p/30fps không kèm tiếng → cắt khung hình ở hai dải phụ đề (2fps) → OCR tại máy
   → gộp các khoảng thời gian → .user.js tiếng Hàn + .srt tiếng Hàn (trong work/oneclick/)
2. Không cần tra bảng thuật ngữ trước khi dịch: .todo.txt từ oneclick
   đã áp dụng sẵn tên riêng (xem quy tắc dịch bên dưới); dịch phần
   tiếng Hàn còn lại trong mỗi dòng.
   Dịch toàn bộ SRT tiếng Hàn sang tiếng Trung phồn thể, ghi lại thành SRT cùng định dạng:
   - Giữ nguyên mốc thời gian và số thứ tự, chỉ dịch phần chữ, một đoạn ứng một đoạn
   - Biệt danh tuyển thủ đổi thành ID tiếng Anh, tướng đổi thành tên tiếng Trung, tên đội giữ nguyên tiếng Anh
   - OCR đọc sai (tên bị đọc lệch, khoảng trắng dính vào nhau) thì tiện tay sửa luôn, đoạn vụn đọc không hiểu thì để trống
   - Số đoạn đã dịch phải bằng số đoạn SRT tiếng Hàn, lệch thì dừng lại báo lệch bao nhiêu đoạn
3. Nạp bản dịch để tạo script tiếng Trung rồi kiểm chứng:
   .venv/bin/python app/cli.py mount --ko-srt work/oneclick/<video-id>.ko.srt --zh-srt <bản-dịch.srt> --video-id <video-id> --out work/oneclick/<video-id>.zh.user.js --json
   .venv/bin/python app/cli.py verify --ko-srt work/oneclick/<video-id>.ko.srt --zh-srt <bản-dịch.srt> --script work/oneclick/<video-id>.zh.user.js --json
4. Báo cáo: số đoạn, đường dẫn file kết quả, kết quả verify, các bước cài đặt
   (kéo .user.js vào Tampermonkey để cài, Chrome phải bật “Allow user scripts”, xem tampermonkey-教學.html)
5. Nếu muốn trang phát: dùng CLI tạo và khởi động máy chủ luôn, đừng đưa lệnh cho người dùng tự chạy:
   .venv/bin/python app/cli.py player --ko-srt work/oneclick/<video-id>.ko.srt --zh-srt <bản-dịch.srt> --video-id <video-id> --out work/oneclick/<video-id>-player.html --serve --json
   (chạy nền thường trực, đưa cho người dùng url mà nó trả về; đã có trang phát rồi thì cli.py serve <file>)
   Đừng bảo người dùng nhấp đúp mở file, file:// sẽ bị YouTube chặn (lỗi 153,
   màn hình đen); thẻ hướng dẫn trên trang phát chỉ là phương án dự phòng.

Quy tắc dịch + tên riêng thường gặp (không cần tra bảng thuật ngữ):
- Bảng thuật ngữ đầy đủ (767 mục) đã được CLI tự áp dụng khi tạo
  .todo.txt (biệt danh→ID tiếng Anh, tên thật→tiếng Trung, tướng→tiếng
  Trung, tên đội). Đừng chạy glossary search từng từ, đừng mở CSV.
- Bộ nhớ dịch (TM): đầu file .todo.txt có thống kê trúng; đoạn đánh dấu
  [TM] đã điền sẵn — chép nguyên, đừng dịch lại; dòng [TM~%] kèm bản dịch
  tham khảo của câu gần giống để sửa theo. File .zh.draft.txt đã điền sẵn
  đoạn trúng, điền chỗ trống rồi đổi tên thành .zh.txt. Verify đạt sẽ tự
  ghi vào work/tm.json.
- Dịch phần tiếng Hàn còn lại trong mỗi dòng .todo.txt; giữ nguyên
  ID/tên đã áp dụng; phần sau || là bản gốc, chỉ để đối chiếu.
- Bảng dưới chỉ là đối chiếu thường gặp (59 mục); verify sẽ kiểm tra
  tên riêng chưa áp dụng — chỉ sửa chỗ nó báo.
기인→Kiin · 캐니언→Canyon · 제카→Zeka · 구마유시→Gumayusi · 라이프→Life · 커리어→Career · 김기인→金基仁 (Kiin) · 김건부→金建敷 (Canyon) · 김건우→金建宇 (Zeka) · 이민형→李珉炯 (Gumayusi) · 김정민→金正敏 (Life) · 오형석→Career · 페이커→Faker · 쵸비→Chovy · 룰러→Ruler · 오너→Oner · 도란→Doran · 페이즈→Peyz · 케리아→Keria · 이상혁→李相赫 (Faker) · 정지훈→鄭志勳 (Chovy) · 박재혁→朴載赫 (Ruler) · 문현준→文炫竣 (Oner) · 최현준→崔玄準 (Doran) · 김수환→金修奐 (Peyz) · 류민석→柳岷析 (Keria) · 한화생명→Hanwha Life (HLE) · 월즈→世界賽 · 우승→冠軍 · 결승→決賽 · 선수→選手 · 감독→教練 · 코치→教練 · 팀→隊伍 · 경기→比賽 · 세트→局/組 · 탑→上路 · 정글→打野 · 미드→中路 · 원딜→AD · 서폿→輔助 · 한타→團戰 · 바론→巴龍 · 전령→先鋒 · 포탑→防禦塔 · 점멸→閃現 · 궁→大絕 · 킬→擊殺 · 데스→死亡 · 어시→助攻 · 솔킬→單殺 · 로밍→遊走 · 시야→視野 · 와드→眼 · 밴픽→BP · 승률→勝率 · 팬→粉絲 · 응원→應援 · 해설→解說

Giới hạn cứng:
- Không tải video lên bất kỳ trang web nào, OCR chạy tại máy
- Không tự ý sửa mốc thời gian, dịch chỉ thay phần chữ
- Vị trí dải phụ đề theo giá trị hiệu chỉnh của kênh mẫu trong README, đổi kênh thì cli.py calibrate xem overlay trước, lệch thì truyền tọa độ bằng --strips, đừng sửa pipeline.py
- Chạy không được thì dừng lại nói rõ bước nào, thông báo lỗi là gì, đừng đoán mò tìm đường vòng

---
