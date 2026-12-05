# Đối chiếu Part B với Part A và góp ý người dùng

Ngày 01/12/2026. Chỉ viết báo cáo này, không sửa Part B. Đối chiếu bản Part B gồm ba slide, 50 dòng; số slide dưới đây là số cục bộ của Part B.

Mốc đọc: `ASTRA-CT-part-b.md` SHA-256 `e9c0f714bc28820667ebcba63aa7791b86a37f095e1f8ddc9732d84384f4418c`; Part A SHA-256 `ffc8f1e19d57f21a49a2a4098ad93f0349d1b2304b83a74679cb619ad440fabf`. Đã đọc ba review giáo viên/CT/cold-read, review-evidence, ghi chú input và các nguồn ASTRA được nêu bên dưới. Không chạy lại mô hình, ứng dụng hoặc benchmark. Phát hiện về nguồn thiếu không đồng nghĩa kết quả được báo là sai.

## B01 — Cần gọi tên dự án nguồn ngay trên slide

**Mức độ:** Cao.

**Vị trí / vấn đề chính xác:** Slide 1, dòng 9–15 dùng phép thử SH12 và 114 kiểm tra Python/16 Node; slide 2, dòng 25–31 dùng lượt mười ảnh trên staging, chính sách mười tệp và kho sách. Đây là bằng chứng từ các checkpoint **Lecturing**, nhưng Part B không gọi tên Lecturing trong phần giải thích. Câu “Nhánh lập kế hoạch MAS được kiểm riêng; ... giao diện chính chưa gọi luồng này” nối ngay sau kết quả SH12 khiến người nghe dễ hiểu chúng là cùng một luồng ASTRA hoặc là bằng chứng nhánh ASTRA đã làm được các việc ấy.

Part A slide 03 đã tách rõ: main ASTRA dùng văn bản tệp làm tài liệu tham khảo; bộ lập kế hoạch MAS vào qua nhánh tích hợp riêng tại mốc đọc. Các con số chính sách cũng không thể chuyển giữa dự án: cấu hình ASTRA `dda6666:src/exam_baseline/resources/input_documents_v1.json` khai báo tối đa **5 tệp, 10 MiB/tệp**, khác **10 tệp, 8 MiB/tệp** của checkpoint Lecturing mà B đang dẫn. Đây là đối chiếu khai báo, không phải lượt nghiệm thu tải tệp mới.

**Câu chữ đề xuất:** Đặt nhãn sau ngay cạnh ví dụ và số liệu ở cả slide 1 lẫn slide 2:

> **THỬ NGHIỆM Ở DỰ ÁN NGUỒN LECTURING — KHÔNG PHẢI KẾT QUẢ QUA GIAO DIỆN ASTRA.** Kết quả đọc ma trận và mười ảnh được dẫn để giải thích kinh nghiệm thiết kế. Chính sách tệp ở đây thuộc checkpoint Lecturing ngày 16/11/2026.

Thay câu nối về MAS bằng:

> Với ASTRA ở mốc `dda6666`/`1ace642`, giao diện gửi yêu cầu và mã tệp; code lấy văn bản đã lưu làm tài liệu tham khảo cho bước soạn. Nhánh `3220e4e` mới đưa tệp gốc qua bộ lập kế hoạch, rồi chuyển kế hoạch sang yêu cầu theo câu. Các phép thử Lecturing ở trên chưa chứng minh đường nhánh này đã chạy qua giao diện ASTRA.

Nếu vẽ hình, dùng hai làn có nhãn như Part A; không đặt mũi tên từ SH12 hoặc mười ảnh sang bước sinh đề ASTRA như một đường chạy đã quan sát.

## B02 — Bộ số “chỉ chủ đề” chưa có nguồn riêng để kiểm lại

**Mức độ:** Cao.

**Vị trí / vấn đề chính xác:** Slide 3, dòng 41–50 nêu **31/31**, **1/31** và kết luận giảm thông tin môn/lớp phải khai. Nguồn đang ghi ở dòng 48 là review-evidence E1/E7 và báo cáo RAG §3 tại `1ace642`. Các đoạn đó hỗ trợ chỉ số 0,9032/0,4570 và giới hạn lọc tài liệu; chưa chỉ ra biên nhận hoặc phép đối chứng “bỏ nhãn môn/lớp” tạo bộ số 31/31–1/31. Trong các tài liệu slide được đọc, bộ số này chỉ xuất hiện ở Part B. Vì vậy chưa thể xác định nó thuộc nguyên mẫu nào, mã nguồn nào, bộ truy vấn nào hoặc đã vào main chưa.

Đây là **khoảng trống truy xuất bằng chứng**, không phải kết luận số liệu sai. Con số 31 ca có nhãn mã chương trình ở E-R2 cũng không tự chứng minh đó là 31 truy vấn của phép thử bỏ nhãn.

**Câu chữ đề xuất:** Nếu chưa có biên nhận riêng, bỏ bullet 31/31–1/31 và câu tương ứng trong ghi chú người nói. Dùng:

> Kết quả có nguồn ở đây là phép đo E-R2: tỷ lệ mã chương trình truy xuất khớp tiền tố kỳ vọng, lấy trung bình trên 31 ca dương có nhãn, đạt 0,9032 với cách dùng gói chủ đề có cấu trúc và 0,4570 với cách truy xuất phẳng. Phép đo này chưa chứng minh có thể bỏ trường môn/lớp của yêu cầu ASTRA.

Nếu giữ kết quả mới, phải thêm câu có thông tin thực tế, không tự điền mốc hoặc số liệu chưa biết:

> Đây là phép thử riêng của nguyên mẫu tìm nguồn chỉ từ chủ đề, chưa phải kết quả của main ASTRA. Bằng chứng đi kèm cần ghi phiên bản mã, danh sách truy vấn, cách xác định gói đúng và biên nhận của ba điều kiện so sánh. Kết quả của phép thử này được tách khỏi E-R2.

## B03 — Ví dụ xuyên suốt bị đổi mà chưa có câu chuyển

**Mức độ:** Vừa.

**Vị trí / vấn đề chính xác:** Part A dùng yêu cầu một câu Toán lớp 12, `f(x) = 2x²`, tính `f′(2)`, đáp án 8; ví dụ đối chiếu là `3x²`, đáp án 12. Part B mở đầu bằng SH12 có 40 yêu cầu, chuyển sang mười ảnh rồi tới `x²` và `3x²` ở slide 3, dòng 37. Không có câu nói đây là các phép thử nguồn độc lập. Người nghe phải tự suy ra vì sao bài toán một câu trở thành 40 yêu cầu hoặc mười ảnh; ngay hệ số của ví dụ quay lại cũng đã đổi.

**Câu chữ đề xuất:** Thêm một câu chuyển ở đầu Part B:

> Ta tiếp tục ví dụ tự tạo ở Part A: một câu tính f′(2) với f(x) = 2x². Phần này xét việc giữ yêu cầu và chọn tài liệu cho câu ấy. Các phép thử 40 yêu cầu và mười ảnh là bằng chứng độc lập từ dự án nguồn, không phải kết quả của ví dụ một câu.

Ở slide 3 thay cặp công thức bằng:

> **Hai ví dụ tự tạo nối tiếp Part A:** f(x) = 2x² cho f′(2) = 8; f(x) = 3x² cho f′(2) = 12. Cả hai lời giải đều lấy đạo hàm rồi thay x = 2, nên cùng cần quy tắc đạo hàm lũy thừa.

Không thêm nhãn “kết quả ASTRA” cho hai ví dụ này. Câu tìm khoảng đồng biến là một nhiệm vụ khác, cần được giới thiệu là ví dụ đối chiếu, không âm thầm thay mục tiêu của câu I.1.

## B04 — Câu mẫu còn là quy tắc xử lý, chưa phải quan sát lặp

**Mức độ:** Vừa.

**Vị trí / vấn đề chính xác:** Slide 1 dòng 5 bắt đầu bằng “Bộ đọc ... giữ ...”; slide 2 dòng 21 là “Bộ lập kế hoạch ... dừng ...”. Cả hai mô tả cách giải pháp hoạt động, chưa nêu các trường hợp giống nhau đã quan sát. Slide 3 dòng 37 dùng “khi chỉ đổi hệ số”, một điều kiện thay vì tần suất có phạm vi rõ. Các đoạn “Mẫu → quyết định” đã đi đúng hướng, nhưng câu mẫu và quan sát cần khớp nhau, theo review CT F02/F06 và góp ý mới nhất.

Riêng slide 2, một lượt có bốn ảnh đọc thiếu và lỗi phân giải hết thời gian không đủ để kết luận mọi nguồn bắt buộc còn đọc một phần đều dẫn tới cùng một cách dừng. Phải giữ nguyên điều kiện của lượt thử, không nâng kết quả đó thành quy tắc phổ quát.

**Câu chữ đề xuất:**

**Slide 1 — quan sát các dòng đặc tả được dẫn:**

> Các dòng đặc tả trong ma trận nguồn đều ghi địa chỉ câu và yêu cầu cần đạt. Vì các trường này lặp lại, bộ đọc cần giữ chúng theo từng hàng trước khi so với bảng tổng hợp; chỗ mâu thuẫn phải được báo theo địa chỉ.

Chỉ dùng câu trên nếu hình hoặc trích bảng đi kèm cho thấy các dòng được nói tới; không thay quan sát bằng lời mô tả bộ đọc. Viết đầy đủ các trường thực sự có trong bảng được trích.

**Slide 2 — quan sát lặp trong lượt mười ảnh:**

> Bốn ảnh còn đọc thiếu trong lượt thử đều đã nhận phản hồi nhưng chưa đủ nội dung ở rìa vùng cắt. Vì phản hồi lặp lại mà vẫn thiếu nội dung, nhóm giữ trạng thái đọc một phần, thay vì coi số phản hồi là số ảnh đã đọc đủ. Trong lượt này, các phần đọc thiếu và lỗi phân giải hết thời gian khiến kế hoạch chưa sẵn sàng; chưa có sinh đề.

**Slide 3 — hai ví dụ tự tạo:**

> Hai lời giải minh họa đều dùng quy tắc đạo hàm lũy thừa rồi thay x = 2. Vì cùng kiến thức và bước giải lặp ở cả hai ví dụ, việc tìm tài liệu có thể bắt đầu từ cùng chủ đề; sau đó vẫn phải đối chiếu mục tiêu cụ thể của từng câu.

Đặt câu “vì ... nên ...” ngay sau quan sát trên slide, không chỉ trong ghi chú. Tần suất ở đây chỉ thuộc các dòng/ảnh/ví dụ đã nêu, không đại diện cho người dùng hoặc mọi đề thi.

## B05 — Có lập luận CT nhưng thiếu nhãn kèm quan hệ rõ

**Mức độ:** Vừa.

**Vị trí / vấn đề chính xác:** Cả ba slide không có mục ánh xạ CT. Slide 1 mô tả tách bước, slide 2 mô tả điều kiện dừng và slide 3 nối câu với tài liệu; người nghe vẫn phải tự xác định trụ nào và tại sao. Part A đã dùng nhãn rõ và giải thích quan hệ, không chỉ ghi một tên ở góc slide.

**Câu chữ đề xuất:** Thêm một dòng có thể nói thành lời dưới phần mẫu → quyết định:

> **Slide 1 — Phân rã:** Tách đọc bảng, giữ địa chỉ và đối chiếu tổng vì mỗi việc tạo một kết quả cần kiểm riêng; dữ liệu địa chỉ được chuyển từ bước đọc sang bước đối chiếu.

> **Slide 2 — Nhận diện mẫu → thiết kế thuật toán:** Các phản hồi vẫn có thể thiếu nội dung, nên thiết kế bước kiểm độ đầy đủ trước khi dùng kết quả đọc để xác lập phạm vi. Lượt thử được dẫn chưa vượt bước chuẩn bị.

> **Slide 3 — Nhận diện mẫu → trừu tượng hóa:** Hai câu có hệ số khác nhưng cùng cần một quy tắc. Vì vậy ta tách phần kiến thức chung khỏi yêu cầu riêng của từng câu để tổ chức việc tìm nguồn. Đây là lý do thiết kế; không tự chứng minh nguyên mẫu đã được nối vào giao diện.

Giữ nhãn dự án nguồn cho hai slide đầu; các ánh xạ trên không biến phép thử Lecturing thành kết quả thực thi ASTRA.

## B06 — Tiêu đề thứ ba và một số từ vẫn cần lời thường

**Mức độ:** Nhẹ.

**Vị trí / vấn đề chính xác:** Tiêu đề slide 3 “Tìm gói theo chủ đề...” dùng “gói” trước khi giải nghĩa. Slide 1 dùng SH12 và YCCĐ; slide 2 dùng staging, render/nhúng; ghi chú slide 3 dùng metadata và hit@5. Đây là những từ người nghe không chuyên không nên phải tự giải mã. Hai tiêu đề đầu nhìn chung dễ hiểu, không cần đổi chỉ để đồng bộ hình thức.

**Câu chữ đề xuất:**

> **Tiêu đề slide 3: Chọn tài liệu phù hợp với từng câu**

> “Gói chủ đề” là nhóm kiến thức, dạng bài, ví dụ và lỗi thường gặp được gom theo một chủ đề. Các số liệu dưới đây đo việc chọn nguồn, chưa đo đáp án của câu sinh ra có đúng hay không.

Dùng “phép thử đọc ma trận nguồn” khi không cần tên SH12; viết “yêu cầu cần đạt” thay YCCĐ. Dùng “môi trường thử nghiệm Lecturing”, “ảnh được tạo từ trang hoặc nằm trong tệp”, “nhãn môn/lớp” và “gói đúng nằm trong năm kết quả đầu” ở chỗ cần giải thích; để tên kỹ thuật ở ghi chú nguồn.

## Điểm nên giữ

**Mức độ:** Thông tin — không yêu cầu sửa.

**Vấn đề đã kiểm:** Part B đã có các đoạn “Mẫu → quyết định”; phân biệt mười phản hồi với đọc đủ; tách hai phép đo ở slide 3; ghi đúng phạm vi 31 ca dương có nhãn cho Curriculum Precision; giữ lưu ý tài liệu không có nhãn phần có thể tới nhiều phần. Những điều này khớp hướng góp ý và review-evidence E1/E7.

**Câu chữ đề xuất:** Giữ nguyên các giới hạn này sau khi bổ sung nguồn và sửa câu chuyển. Đặc biệt giữ rõ “đo việc chọn nguồn, không phải độ đúng đáp án”, “không chạy lại” và “chưa sinh đề” ở đúng phép thử tương ứng.
