# Slide 1 — Giữ địa chỉ từng câu khi đọc ma trận

> **Thử nghiệm nguồn Lecturing — bài học thiết kế, không phải kết quả qua giao diện ASTRA.**

**Nối từ Phần A:** Phần A mô tả mô hình khái niệm ASTRA và các luồng ở mã nguồn. Sau đây là hai phép thử đầu vào riêng ở dự án Lecturing để rút ra bài học thiết kế; đây không phải phần tiếp theo của ví dụ ASTRA một câu.

**Mục đích:** Cho thấy vì sao nhận tệp, đọc nội dung, giữ địa chỉ và đối chiếu số tổng cần các bước riêng.

**Mẫu quan sát:** Trong ma trận SH12, 40 yêu cầu có địa chỉ và yêu cầu cần đạt; bảng tổng hợp còn có những số không khớp đặc tả.

**Câu mẫu (S + tần suất/phạm vi + V + O):** `Dòng yêu cầu | trong cả 40 địa chỉ của ma trận SH12 | đều ghi | yêu cầu cần đạt.`

**Mẫu → quyết định:** Vì mỗi yêu cầu thuộc một địa chỉ riêng, giữ nội dung theo từng câu trước khi đối chiếu bảng tổng hợp. Nếu tổng và chi tiết mâu thuẫn, ghi sai khác tại địa chỉ đó thay vì tự tạo yêu cầu để khớp số.

**Ví dụ vào → ra:** **Vào:** ma trận có 40 yêu cầu; tổng mức nhận biết/thông hiểu/vận dụng là 16/12/12; hai tổng nhận biết lệch đặc tả (3 so với 2; 2 so với 3). **Ra:** giữ đủ 40 yêu cầu và các yêu cầu cần đạt, ghi rõ hai sai khác, không bịa địa chỉ câu.

**Liên hệ CT — Phân rã:** Tách việc đọc bảng, giữ địa chỉ và đối chiếu tổng. Mỗi bước tạo kết quả riêng để bước sau kiểm được.

**Thông điệp chốt:** Giữ địa chỉ và báo mâu thuẫn trước khi lập kế hoạch.

**Phạm vi bằng chứng và giới hạn:** Báo cáo Lecturing ghi nhận replay ma trận offline giữ 40 đơn vị; 114 kiểm tra Python và 16 kiểm tra Node qua, không gọi mô hình (`Grading_Tools/docs/data/SH12-MATRIX-FIDELITY-20261114.md`). Đây là bằng chứng đọc cấu trúc, không chứng minh nội dung học thuật hoặc một đường sinh đề ASTRA.

**Ghi chú người nói:** SH12 là một phép thử Lecturing. Nó cho thấy vì sao giữ địa chỉ hữu ích; không phải kiểm tra giao diện ASTRA hay kết quả của ví dụ ở Phần A.

# Slide 2 — Phản hồi ảnh không có nghĩa là đã đọc đủ

> **Thử nghiệm nguồn Lecturing — bài học thiết kế, không phải kết quả qua giao diện ASTRA.**

**Mục đích:** Cho thấy bước kiểm tra độ đầy đủ phải đứng riêng trước khi xác định phạm vi và soạn đề.

**Mẫu quan sát trong lượt thử:** 4 trong 10 ảnh còn thiếu phần nội dung ở rìa vùng cắt, dù cả 10 ảnh đã có phản hồi.

**Câu mẫu (S + tần suất/phạm vi + V + O):** `Bốn ảnh ở rìa vùng cắt | trong lượt thử 10 ảnh | đều có | nội dung đọc thiếu.`

**Mẫu → quyết định:** Một phản hồi có thể vẫn thiếu nội dung. Vì vậy, ghi riêng trạng thái “đọc một phần”; không tính phản hồi là bằng chứng đã đọc đủ. Khi lượt đọc và bước xác định phạm vi không giải quyết được phần thiếu, dừng trước khi soạn.

**Ví dụ thử nghiệm:** 10 ảnh được chia thành 4 lô (3/3/3/1), tối đa 2 lô chạy cùng lúc. Có 10 phản hồi: 6 ảnh đọc đủ, 4 còn một phần. Bước xác định phạm vi hết thời gian chờ sau 95,31 giây; cả lượt chuẩn bị mất 185,81 giây. Kế hoạch chưa sẵn sàng; không chạy bước soạn từng phần, không chấp nhận và không sinh đề.

**Liên hệ CT — Thiết kế thuật toán:** Kiểm tra từng bước đọc trước khi chuyển sang xác định phạm vi. Kết quả còn thiếu dẫn tới giữ trạng thái chưa đủ và dừng lượt này.

**Thông điệp chốt:** Đếm số phản hồi không thay cho kiểm tra phần nội dung đã đọc.

**Chính sách tệp — hai dự án, hai cấu hình riêng:**

- **Lecturing, chính sách tệp nhỏ trong checkpoint 16/11:** tối đa 10 tệp, 8 MiB mỗi tệp, 16 MiB tổng; tải sách công khai bị từ chối. Thử nghiệm 10 ảnh ở trên là một lượt hàng đợi ảnh riêng, không phải bảo đảm sản phẩm đọc mọi bộ ảnh.
- **ASTRA, cấu hình tại mốc mã `dda6666`:** tối đa 5 tệp, 10 MiB mỗi tệp. Đây là giới hạn khai báo trong cấu hình, không phải kết quả xác nhận tải/đọc thành công mọi loại tệp.

**Phạm vi bằng chứng và giới hạn:** Kết quả 10 ảnh đến từ thử nghiệm hàng đợi ảnh Lecturing trên môi trường staging (`Grading_Tools/docs/data/INTAKE-WORK-QUEUE-20261115.md`); chính sách tệp nhỏ nằm ở checkpoint Lecturing riêng (`Grading_Tools/docs/data/SMALL-LESSON-INTAKE-20261116.md`). Không dùng kết quả này để khẳng định giao diện ASTRA đã đọc ảnh hay sinh đề.

**Ghi chú người nói:** “Mười tệp” của Lecturing không phải “năm tệp” của cấu hình ASTRA. Các giới hạn khác nhau, và cấu hình không tự chứng minh một đường giao diện đã chạy.

# Slide 3 — Tìm tài liệu theo chủ đề, rồi đối chiếu từng câu

**Mục đích:** Giải thích cách một nhóm kiến thức chung có thể giúp tìm tài liệu, trong khi yêu cầu riêng của câu vẫn quyết định nguồn cần dùng.

**Ví dụ mẫu — tự tạo, nối tiếp Phần A; chưa chạy ASTRA:** Hai câu hỏi `f(x)=2x², tính f′(2)` và `f(x)=3x², tính f′(2)` đều dùng quy tắc đạo hàm lũy thừa. Câu hỏi tìm khoảng đồng biến vẫn thuộc chủ đề đạo hàm nhưng cần một dạng thông tin khác.

**Câu mẫu (S + tần suất/phạm vi + V + O):** `Hai lời giải minh họa | trong hai ví dụ tự tạo | đều dùng | đạo hàm lũy thừa rồi thay x = 2.`

**Mẫu → quyết định:** Vì hai ví dụ dùng chung một quy tắc, việc tìm tài liệu có thể bắt đầu từ cùng chủ đề. Sau đó đối chiếu mục tiêu từng câu để chọn phần phù hợp. “Gói chủ đề” ở đây nghĩa là nhóm kiến thức, cách làm, ví dụ và lỗi thường gặp được gom theo một chủ đề.

**Liên hệ CT — Nhận diện mẫu → trừu tượng hóa → thuật toán:** Hai ví dụ lặp cùng cách giải; ta tách kiến thức chung khỏi hệ số riêng, rồi tìm theo chủ đề và đối chiếu yêu cầu của câu. Đây là cách giải thích quyết định thiết kế, không phải bằng chứng ví dụ đã chạy qua ứng dụng.

**Kết quả tìm nguồn — hai phép đo riêng:**

- **So sánh chỉ dùng tên chủ đề:** Theo bản mô tả bộ thử (benchmark brief) do người dùng cung cấp, gói đúng xuất hiện trong 5 kết quả đầu ở 31/31 truy vấn chỉ dùng chủ đề. Cách cũ bắt buộc nhãn môn/lớp đạt 1/31 khi thiếu nhãn, và cũng đạt 31/31 nếu có đúng nhãn môn/lớp. Lợi ích được báo cáo là giảm thông tin môn/lớp phải khai, không tăng mức tìm trúng tối đa. Chưa tìm thấy biên nhận cục bộ cho phép tái kiểm phép so sánh này; chưa chạy lại.
- **Đo mã chương trình:** Báo cáo phép thử Toán THPT cho biết tỷ lệ mã chương trình tìm được khớp phần đầu của mã đã định trước (`Curriculum Precision`), lấy trung bình từng ca, là 0,9032 với cách dùng gói chủ đề có cấu trúc và 0,4570 với cách truy xuất phẳng. Chỉ số này lấy trên 31 ca dương có mã chương trình kỳ vọng.

**Thông điệp chốt:** Chủ đề giúp bắt đầu tìm; yêu cầu cụ thể của câu quyết định phần tài liệu cần xem.

**Phạm vi bằng chứng và giới hạn:** So sánh 31/31 với 1/31 chỉ được báo trong bản mô tả bộ thử do người dùng cung cấp; chưa có mã, tập truy vấn hay biên nhận cục bộ để kiểm lại. Đây không phải kết quả đã tái lập. Phép thử Toán THPT có 40 ca: 32 ca dương và 8 ca thiếu/ngoài phạm vi; chỉ 31 ca dương có mã chương trình kỳ vọng. Chỉ số 0,9032/0,4570 được đối chiếu tĩnh trong `docs/slides/review-evidence.md` (E1; ASTRA `1ace642`, RAG benchmark §3), không phải tỷ lệ 40 ca đạt hoặc độ đúng đáp án. Benchmark ASTRA cũng không chứng minh luồng lập kế hoạch đã qua giao diện chính.

**Ghi chú người nói:** Nói rõ hai ví dụ đạo hàm là ví dụ tự tạo. Với so sánh 31 truy vấn, nói “theo brief, chưa có biên nhận cục bộ để tái kiểm”; lợi ích được nêu là giảm việc phải nhập nhãn môn/lớp.
