# Kế hoạch quay video: Core generation (Huy)

Bản nháp 12/12/2026. Video tập dượt đi kèm: `tmp/demo-video/core-generation-tap-duot.mp4` (trên máy Huy) (2:41, chế độ demo, không gọi AI, không tiếng, **không dùng để nộp**).

## 1. Yêu cầu nộp (theo bảng trên lớp)

- [ ] Một video cho chức năng "Core generation".
- [ ] Trong video có nhiều flow: happy flow và exceptional flow.
- [ ] Thuyết minh tiếng Việt, **giọng thật, không dùng AI**.
- [ ] Upload YouTube ở chế độ **Unlisted hoặc Public**, không để Private.

## 2. Cần biết trước khi quay

| Điểm | Thực tế trên `main` | Cách xử lý |
| :--- | :--- | :--- |
| "Bật thêm bước lập kế hoạch khi thiết lập đề THPT" | Công tắc này đã bị gỡ (commit `eeeeeb5`, 10/12). Không còn gì để bấm. | Bỏ câu này khỏi mô tả chức năng, hoặc bật lại công tắc trước khi quay. **Cần nhóm quyết.** |
| Lập kế hoạch tự động | Chỉ chạy khi tạo đề THPT **qua Chat** ở chế độ có AI thật. | Quay chương 5 bằng Chat. |
| Bài luyện SAT, IELTS, TOEIC, TOEFL, ACT | Chỉ tạo qua Chat, cần API key. 4–20 câu, 5–180 phút (có tìm web thì tối đa 120). Không nhận tệp đính kèm. | Chưa tập dượt được (demo không gọi AI). Thử một lần trước khi quay. |
| Chế độ demo | Chỉ mở Toán THPT và V-ACT. | Video nộp phải quay với AI thật. |
| PDF trên macOS | Đã sửa: [PR #123](https://github.com/ndmhuy/ASTRA/pull/123) đã merge vào `main` (`975f198`). | Quay bằng bản clone mới của `main`. |
| Python trên Mac này | Chỉ có 3.14. Bước lập kế hoạch MAS cần **CPython 3.11**. Với 3.14, đề THPT tạo qua Chat báo "Chưa chạy được bước lập kế hoạch…"; **Soạn từ mẫu** vẫn chạy. | Cài Python 3.11 trước (mục 3). Nếu không cài, bỏ chương 5 và chỉ tạo đề THPT bằng **Soạn từ mẫu**. |

## 3. Chuẩn bị (làm một lần)

1. Cài Python 3.11 (tự chạy, cần mạng):

```bash
brew install python@3.11
```

2. Clone mới `main` (tủ đề trống, môi trường được tạo đúng bằng 3.11):

```bash
git clone https://github.com/ndmhuy/ASTRA.git ~/Documents/ASTRA-quay
```

Rồi chạy app (lần đầu mất vài phút để cài thư viện):

```bash
cd ~/Documents/ASTRA-quay && python3.11 scripts/run_app.py
```

3. Tự dán API key vào **Kết nối AI**. **Không quay cảnh dán key**, hoặc làm trước khi bấm ghi.
4. Kiểm tra quota: một lần quay đủ tốn khoảng 7 lượt sinh đề thật, chưa kể quay lại.
5. Cửa sổ trình duyệt 1440×900, zoom 100%, tắt thông báo, ẩn thanh bookmark.
6. Ghi màn hình bằng QuickTime (Cmd+Shift+5) kèm micro. Bật tùy chọn hiện cú nhấp chuột.
7. Tệp để sẵn trên Desktop:
   - `examples/thpt/verified-inputs/ma-tran-toan-12-khao-sat-ham-so.csv` (ma trận hợp lệ).
   - Một tệp ảnh hoặc `.zip` (sai định dạng).
   - Một tệp lớn hơn 10 MiB (quá dung lượng).

## 4. Kịch bản (một video, 7 chương)

Ký hiệu: ✅ đã bấm trong lúc tập dượt · 📄 đọc từ code, **cần thử với AI thật trước khi quay**.

### Mở đầu (0:20)
Nói: ASTRA là gì, video này trình bày phần sinh đề, gồm những chương nào.

### Chương 1. Đề THPT 7 môn (khoảng 3:00)

| Bước | Bấm | Cần thấy |
| :--- | :--- | :--- |
| 1 ✅ | **Soạn từ mẫu** | Hộp "Tạo đề từ mẫu", nhãn "Dùng AI thật" |
| 2 ✅ | **Chọn môn (7)**, rê qua đủ 7 môn | Đủ 7 môn (📄 chỉ bấm được hết khi có AI thật) |
| 3 ✅ | **Xem thêm** → **Thu gọn** | Cấu trúc 3 phần |
| 4 ✅ | **Tạo đề thi** (Toán) | Thanh tiến trình, bảng "Đang suy nghĩ" |
| 5 ✅ | Lướt đề từ Phần I đến III (📄 bấm chip Phần) | Trắc nghiệm, đúng/sai, trả lời ngắn |
| 6 ✅ | **Xem đáp án** | Bảng rà soát từng câu |
| 7 ✅ | **Xem trước PDF** → **Đã kiểm tra, phê duyệt bản này** | PDF, nhãn "Đã duyệt" |
| 8 ✅ | **Xuất** (📄 chọn PDF rồi Word) | Menu định dạng, tệp được tải về |
| 9 ✅ | **Lịch sử phiên bản** | Phiên bản 1 |

Exceptional flow:
- 📄 Mở hộp mẫu đề rồi **Huỷ** hoặc phím Esc: không tạo gì.
- 📄 **Đính kèm tài liệu** với tệp sai định dạng, rồi tệp quá 10 MiB ("Mỗi tài liệu tối đa 10 MiB.").
- 📄 Bấm xuất khi chưa duyệt: app yêu cầu xem trước PDF và phê duyệt trước.

Để có thêm một môn khác Toán, tạo thêm một đề (ví dụ Vật Lý) và chỉ lướt kết quả.

### Chương 2. Đề V-ACT 120 câu, 150 phút (khoảng 1:30 sau khi tua)

| Bước | Bấm | Cần thấy |
| :--- | :--- | :--- |
| 1 ✅ | **Tạo đề mới** → **Soạn từ mẫu** → chọn **ĐGNL ĐHQG-HCM** | 120 câu · 150 phút |
| 2 ✅ | **Xem thêm** | 5 phần kèm khoảng câu |
| 3 ✅ | **Tạo đề thi** | Tiến trình theo từng phần |
| 4 ✅ | Bấm 5 chip: Tiếng Việt, Tiếng Anh, Toán học, Logic & Số liệu, Suy luận KH | Nhảy đúng phần |
| 5 ✅ | Lướt phần Suy luận khoa học | Đoạn dữ liệu dùng chung cho nhiều câu, công thức |

### Chương 3. Bài luyện ngắn qua Chat (khoảng 2:00) 📄

1. **Tạo đề mới**, gõ: `Tạo bài luyện SAT Math 8 câu trong 12 phút` → gửi → xác nhận tạo.
2. Gõ thêm một yêu cầu IELTS hoặc TOEIC, lần này bảo tìm tài liệu trên web.
3. Nói rõ TOEFL và ACT làm tương tự.

Exceptional flow:
- `Tạo bài luyện IELTS 50 câu trong 30 phút` → app báo giới hạn 4–20 câu và **không tự đổi thông số**.
- Đính kèm tệp rồi yêu cầu bài SAT → app báo chưa dùng được tài liệu đính kèm.
- Chỉ gõ `Tạo bài luyện TOEIC` → app hỏi lại số câu và số phút.
- ✅ Chưa có key hoặc key sai → "Mã kết nối hiện tại chưa dùng được".

### Chương 4. Dạng câu hỏi và sửa câu (khoảng 1:30)

1. ✅ Trên đề Toán: chỉ một câu trắc nghiệm, một câu đúng/sai, một câu trả lời ngắn.
2. ✅ Trên đề V-ACT: chỉ đoạn văn dùng chung.
3. 📄 Chỉ bảng, đồ thị hoặc hình trong đề (chọn đề thật có hình, có thể là Địa hoặc Toán).
4. ✅ Rê vào câu 1 → **Chỉnh sửa** (📄 đổi đề bài → **Lưu thay đổi**).
5. 📄 **Giải kiểm tra lại** và **Duyệt câu** trong tab Xem đáp án.

Exceptional flow: 📄 cảnh báo "Cảnh báo hình vẽ / bảng biểu" nếu đề thật có (không ép được).

### Chương 5. Lập kế hoạch và cảnh báo thiếu dữ liệu (khoảng 1:30) 📄

1. **Tạo đề mới** → đính kèm ma trận CSV, loại **Ma trận**.
2. Gõ: `Soạn đề Toán THPT theo ma trận đính kèm` → xác nhận.
3. Chỉ giai đoạn **Lập kế hoạch** trong tiến trình.

Exceptional flow: dùng ma trận có chủ đề ngoài kho tham chiếu để hiện khối "Dữ liệu đầu vào cần kiểm tra", rồi sửa theo gợi ý. **Phải thử trước** để biết ma trận nào kích hoạt được.

### Chương 6. Theo dõi, tạm dừng, dừng, tiếp tục (khoảng 1:30)

1. ✅ Tạo một đề V-ACT → **Tạm dừng** → thấy "Đã tạm dừng… Đã lưu x/120 câu" → **Tiếp tục**.
2. ✅ Tạo đề khác → **Dừng** → **Tiếp tục**.

Exceptional flow:
- ✅ Bấm **Tạm dừng** đúng lúc đề vừa xong → "Không có phiên đang chạy để tạm dừng".
- 📄 Tắt Wi-Fi giữa lúc sinh đề → lỗi → bật lại → **Thử lại phần còn thiếu**.

### Kết (0:20)
Tóm tắt 6 ý đã trình bày.

## 5. Thời gian

| Việc | Ước lượng | Cơ sở |
| :--- | :--- | :--- |
| Video hoàn chỉnh | 11–13 phút | Cộng các chương trên. Bấm thuần trong bản tập dượt là 2:41, phần còn lại là lời nói và các flow cần AI. |
| Chờ sinh đề Toán THPT | khoảng 3 phút | Benchmark trong repo (186 giây, Haiku 5.5, song song). Model hoặc proxy khác sẽ khác. |
| Chờ V-ACT, bài luyện, môn khác, đề có lập kế hoạch | **chưa đo** | Chạy thử mỗi loại một lần và ghi lại trước ngày quay. |
| Một buổi quay (chạy thử, quay, quay lại) | khoảng 2 giờ | Giả định: mỗi chương quay 2 lần. |
| Cắt, tua, upload | khoảng 1 giờ | Giả định. |

Giữ video liền mạch: quay một lần cho mỗi chương, không cắt ngang thao tác. Đoạn chờ thì **tua 4–8 lần và ghi chữ "tua nhanh"**, không xóa. Trong lúc chờ có thể nói trước ý của chương sau.

## 6. Sau khi quay

- [ ] Xem lại toàn bộ: không lộ API key, email, thông báo cá nhân.
- [ ] Mọi flow trong mục 4 đều có hình.
- [ ] Upload YouTube, chọn **Unlisted**, mở link bằng cửa sổ ẩn danh để kiểm tra.
- [ ] Nộp link. Mỗi thành viên quay phần của mình.
