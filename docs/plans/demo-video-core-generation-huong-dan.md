# Hướng dẫn quay và lời thoại: Core generation

Tên nút dưới đây lấy từ bản `main` 975f198, đã bấm thử ngày 12/12.
Phần in *nghiêng* sau chữ **Nói:** là lời thoại, đọc bằng giọng thật.

## 0. Chia phần: cái gì quay bằng AI thật, cái gì bằng demo

| Phần | Chế độ | Lý do |
| :--- | :--- | :--- |
| 1. Đề THPT Toán đầy đủ | **AI thật** | Đã chạy thành công, 2 phút. |
| 2. Bước lập kế hoạch và cảnh báo thiếu tài liệu | **AI thật** | Demo không có lập kế hoạch. |
| 3. Tạm dừng, tiếp tục, dừng | **AI thật** | Demo tạo 120 câu trong 1 giây, không kịp bấm. |
| 4. Bài luyện SAT và lỗi vượt giới hạn | **AI thật** | Demo tắt AI trong Chat. |
| 5. V-ACT đủ 120 câu | **Demo** | V-ACT thật hỏng ở 78/120. |

Demo chỉ mở **Toán** và **V-ACT**, 6 môn còn lại bị mờ. Vì vậy hãy cho xem danh sách 7 môn ở phần 1.

## 1. Chuẩn bị

Mở Terminal thứ nhất, chạy bản AI thật (cổng 8001):

```bash
cd ~/Documents/ASTRA-quay311 && python3.11 scripts/run_app.py
```

Đợi trang mở xong rồi mở Terminal thứ hai, chạy bản demo (cổng 8002). Không dùng `run_app.py` cho demo vì nó luôn ép chạy AI thật.

```bash
cd ~/Documents/ASTRA-quay311 && \
EXAM_DEMO_MODE=1 EXAM_PROVIDER=mock EXAM_MODEL=mock-fixture-v1 \
ASTRA_AGENT_ENABLED=false EXAM_UI_OUTPUT_ROOT=runs/demo \
.venv/bin/python -m uvicorn exam_baseline.api.app:create_web_app --factory --app-dir src --host 127.0.0.1 --port 8002
```

Trước khi bấm ghi:

- Chỉ mở **một tab** cho mỗi cổng. Hai tab cùng cổng sẽ báo "Tủ đề đã được cập nhật trong tab khác".
- Phóng cửa sổ trình duyệt toàn màn hình để thấy đủ 3 cột: **Tủ đề**, đề thi, **Cùng soạn đề** (chat).
- Góc trái dưới phải ghi **API key đã lưu**. Không mở ô đó khi đang quay.
- Tắt thông báo (Focus), tắt ứng dụng khác.
- Bấm `Cmd+Shift+5`, vào **Options**, chọn **Microphone**, chọn **Record Entire Screen**.

## 2. Mở đầu (khoảng 30 giây)

Bấm **Vào ngay** ở màn chào (bản 8001).

**Nói:** *Em là Huy. Video này giới thiệu chức năng tạo đề của ASTRA: tạo đề thi thử THPT, đề đánh giá năng lực V-ACT, bài luyện ngắn, và cách tạm dừng, tiếp tục khi đang tạo.*

## 3. Phần 1: Đề THPT Toán đầy đủ (AI thật)

| Bước | Bấm | Nói |
| :--- | :--- | :--- |
| 1 | **Tạo đề mới** (góc trái trên) | *Em bắt đầu một đề mới.* |
| 2 | **Soạn từ mẫu** | *Cách nhanh nhất là soạn từ mẫu có sẵn.* |
| 3 | **Chọn môn (7)**, rê chuột qua 7 môn | *ASTRA hỗ trợ bảy môn: Toán, Lý, Hóa, Sinh, Sử, Địa và Tiếng Anh.* |
| 4 | **Toán Học** | *Em chọn Toán, 22 câu, 90 phút, đúng cấu trúc đề tốt nghiệp.* |
| 5 | **Tạo đề thi** | *Trên thanh tiến độ, ASTRA lần lượt tra cứu tài liệu, soạn câu hỏi, giải lại để kiểm tra đáp án, rồi rà soát toàn đề.* |
| 6 | Đợi khoảng 2 phút đến khi báo "Đã soạn xong 22 câu" (có thể cắt đoạn chờ khi dựng) | *Đề đã xong với đủ 22 câu.* |
| 7 | Cuộn đề qua Phần I, II, III | *Đề có ba phần: trắc nghiệm nhiều lựa chọn, đúng sai, và trả lời ngắn, kèm công thức, bảng biến thiên và hình minh họa khi cần.* |
| 8 | **Xem đáp án** | *Đây là đáp án của đề.* |
| 9 | **Xem trước PDF**, cuộn các trang | *Bản PDF được dàn trang như đề thi thật.* |
| 10 | **Đã kiểm tra, phê duyệt bản này** | *Giáo viên xem lại rồi mới phê duyệt. Chưa phê duyệt thì chưa xuất được.* |
| 11 | **Xuất**, rồi **PDF (.pdf)** | *Sau đó xuất ra PDF, Word, LaTeX hoặc Markdown.* |

**Nếu báo "Chưa tạo được đề thi hợp lệ":** bấm **Thử tạo lại** và quay tiếp. **Nói:** *Khi AI trả về nội dung sai định dạng, ASTRA không xuất đề lỗi mà yêu cầu thử lại.* Lượt Toán từ mẫu đã thử được 1 đạt, 1 hỏng.

## 4. Phần 2: Lập kế hoạch và cảnh báo thiếu tài liệu (AI thật)

| Bước | Bấm | Nói |
| :--- | :--- | :--- |
| 1 | **Tạo đề mới** | *Ngoài mẫu có sẵn, giáo viên có thể yêu cầu bằng lời.* |
| 2 | Gõ `Soạn đề thi thử Toán THPT`, bấm nút mũi tên gửi | *Em gõ yêu cầu trong khung chat.* |
| 3 | **Tạo đề ngay** | *Khi tạo đề THPT qua chat, ASTRA thêm một bước lập kế hoạch cho từng câu trước khi soạn.* |
| 4 | Đợi khoảng 40 giây đến khi hiện **Cảnh báo về dữ liệu đầu vào**, cuộn danh sách | *Đây là luồng ngoại lệ. Tài liệu tham khảo chưa đủ cho một số câu, nên ASTRA chỉ ra câu nào còn thiếu thay vì tự bịa ra đề.* |
| 5 | Chỉ vào **Chỉnh cấu hình** và **Thử tạo lại** | *Giáo viên có thể chỉnh cấu hình, bổ sung tài liệu hoặc thử lại.* |

Kết quả này lấy từ 1 lần chạy. Lần khác có thể không thiếu tài liệu và đề được tạo luôn, khi đó chỉ cần giới thiệu bước lập kế hoạch.

## 5. Phần 3: Tạm dừng, tiếp tục, dừng (AI thật)

| Bước | Bấm | Nói |
| :--- | :--- | :--- |
| 1 | **Tạo đề mới**, **Soạn từ mẫu**, chọn **ĐGNL ĐHQG-HCM (V-ACT)**, **Tạo đề thi** | *Đề đánh giá năng lực dài 120 câu, nên em dùng để minh họa việc điều khiển tiến trình.* |
| 2 | Đợi khoảng 25 giây, bấm **Tạm dừng** | *Em tạm dừng giữa chừng.* |
| 3 | Đợi đến khi hiện "Đã tạm dừng… Đã lưu …/120 câu" | *Phần đã soạn được lưu lại.* |
| 4 | **Tiếp tục** | *Bấm tiếp tục thì ASTRA soạn tiếp từ chỗ đã lưu, không làm lại từ đầu.* |
| 5 | Đợi khoảng 10 giây, bấm **Dừng** | *Em cũng có thể dừng hẳn.* |
| 6 | Bấm một đề khác ở **Tủ đề**, rồi bấm lại đề vừa dừng | *Đề đã dừng vẫn nằm trong tủ đề, lúc nào cũng tiếp tục được.* |

Dừng ở bước 5, không đợi chạy hết 120 câu.

## 6. Phần 4: Bài luyện ngắn qua Chat (AI thật)

| Bước | Bấm | Nói |
| :--- | :--- | :--- |
| 1 | **Tạo đề mới** | *ASTRA còn tạo bài luyện ngắn cho SAT, IELTS, TOEIC, TOEFL và ACT.* |
| 2 | Gõ `Tạo bài luyện SAT Reading and Writing 5 câu, làm trong 10 phút`, gửi | *Em nêu số câu và thời gian ngay trong yêu cầu.* |
| 3 | **Tạo đề ngay** | *ASTRA nhắc lại cấu hình để em xác nhận.* |
| 4 | Đợi khoảng 20 giây, cuộn đề, bấm **Xem đáp án** | *Bài có đoạn đọc, câu hỏi và đáp án.* |
| 5 | **Tạo đề mới**, gõ `Tạo bài luyện IELTS 30 câu trong 3 phút`, gửi | *Thử một yêu cầu vượt giới hạn.* |
| 6 | Chỉ vào câu trả lời | *Bài luyện hỗ trợ từ 4 đến 20 câu, từ 5 đến 180 phút. ASTRA báo rõ và không tự ý đổi số của giáo viên.* |

## 7. Phần 5: V-ACT đủ 120 câu (demo, `http://localhost:8002`)

| Bước | Bấm | Nói |
| :--- | :--- | :--- |
| 1 | Mở tab cổng 8002, **Vào ngay** | *Phần này em chạy chế độ demo, dùng dữ liệu cài sẵn, không gọi AI, để xem trọn một đề 120 câu.* |
| 2 | **Tạo đề mới**, **Soạn từ mẫu**, chọn **ĐGNL ĐHQG-HCM (V-ACT)**, **Tạo đề thi** | *V-ACT gồm 120 câu trong 150 phút.* |
| 3 | Cuộn đề, chỉ các phần: Tiếng Việt, Tiếng Anh, Toán học, Logic và số liệu, Suy luận khoa học | *Đề chia theo các phần Tiếng Việt, Tiếng Anh, Toán, Logic và phân tích số liệu, Suy luận khoa học.* |
| 4 | **Xem trước PDF** | *Bản PDF của đề.* |
| 5 | **Đã kiểm tra, phê duyệt bản này** | *Em phê duyệt bản này.* |
| 6 | **Xuất**, **PDF (.pdf)** | *Và xuất ra PDF.* |

**Kết (nói):** *Trên đây là chức năng tạo đề của ASTRA, gồm luồng thành công và các luồng ngoại lệ. Em cảm ơn thầy cô.*

## 8. Sau khi quay

- Tắt 2 Terminal bằng `Ctrl+C`.
- Thu hồi API key đã gửi trong chat. Key vẫn nằm trong `~/Documents/ASTRA-quay311/.env`.
- Đăng YouTube ở chế độ **Không công khai** (Unlisted), không để Riêng tư.
