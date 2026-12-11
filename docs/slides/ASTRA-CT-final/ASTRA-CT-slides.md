% ASTRA: Từ yêu cầu đến đề có thể kiểm chứng
% Computational Thinking · Nhóm ASTRA
% 2026

# Giáo viên cần đề đúng yêu cầu, không chỉ câu chữ trôi chảy

ASTRA là ứng dụng nhóm xây dựng để hỗ trợ giáo viên soạn và kiểm tra đề.  
AI có thể viết nhanh nhưng vẫn có thể sai câu, sai đáp án hoặc bỏ mất ràng buộc.  
Bài toán là biến yêu cầu và tài liệu thành câu hỏi, đáp án, lời giải và phần cần xem lại.  
ASTRA hướng tới một bản đề để giáo viên kiểm tra và quyết định trước khi dùng.

**Thông điệp:** ASTRA hướng tới một gói đề để giáo viên quyết định. Lịch sử Lecturing ở phần sau là bài học tham khảo, không phải kết quả chạy ASTRA.

# Một yêu cầu nhỏ cho thấy đầu vào nào phải đi với đầu ra

| Đầu vào minh họa | Đầu ra minh họa tương ứng |
| --- | --- |
| “Soạn một câu trắc nghiệm Toán 12 về giá trị đạo hàm, bốn lựa chọn.” | **Đề học sinh — I.1:** Cho $f(x)=2x^2$. Tính $f'(2)$. A. 2 · B. 4 · C. 8 · D. 16. |
| Một phần, một câu; chưa chọn thời lượng; không có tệp. | **Riêng giáo viên:** Đáp án C; $f'(x)=4x$, nên $f'(2)=8$. |
| — | **Cần xem lại:** ví dụ tự tạo này chưa chạy qua quy trình ASTRA. |

**Thông điệp:** Câu hỏi, đáp án, lời giải và nhận xét phải nối cùng mã câu/ý, như I.1 hoặc II.2a.

*Ví dụ tự tạo để giải thích cấu trúc — không phải kết quả ứng dụng.*

# Từ lời nhờ đến đặc tả đầu vào và đầu ra

| Đầu vào | Đầu ra mục tiêu |
| --- | --- |
| `request: String`; `scope: Record` — môn, lớp, chủ đề | `studentPaper: List<Question>` — đề học sinh |
| `blueprint: Record` — phần, dạng câu, số lượng, thời lượng? | `teacherKey: List<Key>` — đáp án, giải thích, nguồn |
| `references: List<Document>` — có thể rỗng; giữ trạng thái đọc | `reviewFindings: List<Issue>` — câu và lý do cần xem lại |
| — | `DraftPackage OR Clarification`; giáo viên duyệt là bước riêng |

**Question** giữ mã câu, phần, chủ đề, mức độ, dạng, điểm và nội dung; đáp án dùng cùng mã. `String` là văn bản; `List` là danh sách; `Record` là nhóm trường; `?` nghĩa là tùy chọn.

*Mô hình khái niệm, không phải tên trường API.*

# Phạm vi dự kiến rộng hơn phạm vi đã đo

| Phần | Phạm vi công bố trong đề xuất |
| --- | --- |
| Đầu vào | Lời nhờ; ma trận đề tùy chọn; tài liệu PDF, DOCX, TXT, MD, CSV, JSON |
| Đầu ra | Đề học sinh PDF, DOCX, TEX hoặc Markdown; đáp án giáo viên JSON |
| Môn/định dạng | 7 môn THPT và V-ACT |
| Phần chưa chọn | Ngữ văn không phải trọng tâm trắc nghiệm; Tin học, Công nghệ, GDKT&PL còn thiếu tài liệu tham khảo |

**Đường kiểm đã báo cáo:** benchmark sinh–kiểm–sửa hẹp trên bài Toán nguyên hàm/tích phân. Đây không phải xác nhận chất lượng của cả 7 môn, V-ACT hoặc mọi loại tệp.

**Thông điệp:** Công bố phạm vi và chứng minh phạm vi là hai việc khác nhau.


# Cấu trúc đề lặp lại; câu hỏi thì thay đổi

**Nhận diện mẫu · câu đầy đủ:** “Trong khung Toán THPT cố định dùng ở benchmark ASTRA, mỗi đề luôn có 12 câu trắc nghiệm, 4 câu đúng/sai với 4 ý mỗi câu, và 6 câu trả lời ngắn.”

**Trừu tượng hóa:** giữ phần, dạng, chủ đề, mức độ, điểm và mã câu để tạo/kiểm; chỉ gác câu chữ riêng khi đang kiểm cấu trúc. Khi giải, vẫn phải giữ nguyên nội dung đầy đủ.

| Hai ví dụ tự tạo | Phần lặp | Phần thay đổi |
| --- | --- | --- |
| $f(x)=2x^2$, hỏi $f'(2)$ → 8 | Lấy đạo hàm rồi thay $x=2$ | Hệ số và đáp án |
| $f(x)=3x^2$, hỏi $f'(2)$ → 12 | Cùng quy tắc lũy thừa | Hệ số và đáp án |

**Thông điệp:** Một mô hình chung giúp thay dữ kiện mà vẫn giữ được thứ cần kiểm.

# Chia bài toán thành năm phần, rồi quy định thứ tự xử lý

**Decomposition — năm phần có bàn giao:**

1. Nhận yêu cầu và dựng khung đề.
2. Tìm nguồn theo câu khi cần.
3. Soạn câu và hình khi cần.
4. Giải thử độc lập, rà soát, sửa câu được chọn.
5. Giáo viên duyệt và xuất; hội thoại giữ ngữ cảnh.

**Algorithmic Design — luồng thiết kế:** xác nhận → đọc/kiểm đầu vào → tìm nguồn khi cần → soạn theo phần → giải và rà soát → sửa tối đa một lượt → giáo viên duyệt/xuất.

**Không tải tệp:** dùng yêu cầu đã rõ và kho nguồn sẵn có. Nếu cần căn cứ mà kho/tệp không cung cấp được, hoặc chưa rõ phạm vi, hỏi lại trước khi soạn. Mã câu/ý nối các bước.

**Thông điệp:** Phân rã cho biết ai làm việc nào; thuật toán cho biết thứ tự và điều kiện dừng.

# Đọc nhiều bước để biết khi nào phải dừng

**Lịch sử Lecturing — bài học thiết kế, không phải lượt chạy ASTRA.**

| Lần thử | Điều quan sát được | Quyết định rút ra |
| --- | --- | --- |
| Ma trận SH12 | Giữ 40 yêu cầu có mã câu/ý; báo mâu thuẫn bảng tổng hợp; thử offline không gọi model. | Giữ yêu cầu theo mã câu/ý, báo xung đột. |
| 10 ảnh rời | 6 ảnh đọc đủ, 4 còn thiếu; bước xác định phạm vi hết giờ; không sinh đề. | Phản hồi không đồng nghĩa đọc đủ; dừng khi còn thiếu. |
| Sách 199 trang | Chỉ mục cục bộ đủ 199 trang, nhưng không chứng minh phạm vi học thuật; không sinh đề. | Có chỉ mục không đồng nghĩa đã xác nhận phạm vi. |

**Thông điệp:** Chưa đủ căn cứ thì dừng, không đoán.

# Hai phép đo truy xuất trả lời hai câu hỏi khác nhau

**31 truy vấn trong phép so sánh được cung cấp chỉ nêu chủ đề:**

| Cách tìm | Chủ đề đúng trong 5 kết quả đầu |
| --- | ---: |
| Cách cũ khi thiếu nhãn môn/lớp | 1/31 |
| Cách cũ khi có nhãn đúng | 31/31 |
| Cách topic-first chỉ dùng chủ đề | 31/31 |

**Quyết định:** tìm theo chủ đề để giáo viên không phải biết trước nhãn môn/lớp. Đưa nguồn phù hợp cho câu đang soạn. Kết quả không cho thấy mức tìm trúng tối đa cao hơn; chưa được chạy lại độc lập trong lần làm slide.

**Phép đo khác:** `Curriculum Precision` của gói chủ đề có cấu trúc là 0,9032, so với 0,4570 của cách tìm phẳng; trung bình trên 31 ca dương có mã chương trình kỳ vọng. Đây là mức khớp nguồn, không phải độ đúng đáp án.

**Thông điệp:** Giảm dữ liệu phụ phải nhập là một lợi ích riêng với chất lượng câu hỏi.

# Đổi thứ tự tạo mã đề; đổi cách suy luận cần phép kiểm mới

**Đã có trong Lecturing:** đổi thứ tự câu/lựa chọn và lưu ánh xạ để chuyển đáp án theo bản in mới. Nội dung câu không đổi.

**Hướng tạo biến thể (mutation):** thay tham số, dữ kiện hoặc điều kiện; chương trình tính lại đáp án và kiểm các lựa chọn.

**Ví dụ tự tạo:** hộp có 3 bi đỏ và 2 bi xanh; rút 2 lần có hoàn lại. “Cả hai đỏ” = 9/25. Hỏi “ít nhất một lần xanh” = 16/25. Bỏ hoàn lại thì “cả hai đỏ” = 3/10. Đây là những thay đổi khác nhau; không phải đổi thứ tự lựa chọn.

**Bằng chứng và giới hạn:** code của Lecturing lưu ánh xạ bản in; chưa có benchmark ASTRA cho độ mới, mức gần trùng, độ đúng hoặc thời gian giáo viên khi thay đổi ngữ nghĩa.

**Thông điệp:** Xáo trộn bản in không chứng minh đã tạo ra cách suy luận mới.

# LLM đề xuất biến thể; nguồn và phép tính vẫn phải kiểm

**Ý tưởng:** dùng mô hình ngôn ngữ (LLM) để gợi ý cách hỏi/biểu diễn khác, thay vì phải viết tay trước một thư viện khổng lồ các mẫu. LLM tạo ứng viên; luật, nguồn và lời giải độc lập quyết định ứng viên có được giữ hay không.

**Với số liệu cần nguồn thật:** giữ dữ kiện, vị trí nguồn và quyền sử dụng; code tính lại tổng/tỷ lệ; thiếu chuỗi thì báo thiếu, không tự bịa số.

**Bài học từ kho Lecturing:** 304 chuỗi dữ liệu chỉ dựa trên trích xuất tự động, chưa người duyệt. Không dùng trạng thái kiểm kê nguồn làm điểm chất lượng câu hỏi.

**Đánh giá còn cần làm:** trên cùng một ma trận, so sánh câu gốc, biến đổi theo luật, LLM đề xuất và kết hợp; đo đúng đáp án, các họ suy luận khác nhau, câu gần trùng, thời gian giáo viên sửa, token và lỗi nguồn.

**Thông điệp:** LLM giúp đề xuất ứng viên; chưa có kết quả chứng minh tăng độ đa dạng hay chất lượng.

# Tách vai trò để kiểm tra độc lập hơn

| Vai trò | Việc được giao |
| --- | --- |
| Người soạn AI (Composer) | Viết câu, lựa chọn, đáp án và lời giải. |
| Người vẽ AI (Illustrator) | Tạo mã hình theo yêu cầu của câu. |
| Người giải thử AI (Blind Solver) | Giải từ đề và lựa chọn, không nhận đáp án của Composer. |
| Người rà soát AI (Reviewer) | Đối chiếu bất đồng, gắn câu cần xem lại. |
| Mã kiểm tự động | Kiểm số lượng, mã câu/ý, cấu trúc và phép tính được hỗ trợ. |

**Mẫu → quyết định:** soạn và tự kiểm trong cùng lượt có thể lặp lại một giả định; tách dữ liệu Solver nhìn thấy tạo ra một phép giải độc lập hơn. Các vai trò vẫn có thể cùng sai.

**Cấu hình v2:** dùng nhãn proxy Haiku 5.5 theo báo cáo. Chưa có đối chứng cùng v2 giữa các model/mức suy luận. Một lượt sửa là giới hạn cấu hình thử, chưa chứng minh tối ưu.

**Thông điệp:** Độ tin cậy đến từ trách nhiệm và phép kiểm, không từ tên model.

# Từ giải lại và gộp cờ sang sửa theo câu

v1 giải thêm một lượt và gộp cảnh báo; v2 sửa theo mã câu.

| Cấu hình | Đúng trước → sau vòng kiểm/sửa | Câu đúng bị báo nhầm (FP) |
| --- | ---: | ---: |
| v1 tuần tự | 58 → 52/66 | 9 → 19 |
| v1 song song | 54 → 46/66 | 5 → 18 |
| v2 tuần tự | 55 → 65/66 | 2 |
| v2 song song | 63 → 65/66 | 0 |

**v2, tối đa một lượt:** lỗi quy rõ cho khâu soạn → sửa câu rồi giải lại; còn lại → Solver giải lại. Giữ câu ngoài danh sách sửa. Sáu lượt v2 ghi nhận 0 câu đúng thành sai; mỗi cấu hình vẫn còn 1 câu sai không bị gắn cờ.

**Giới hạn:** v1/v2 còn thay prompt và quy trình; bảng không tách riêng tác dụng của sửa theo câu. Nhãn “đúng” chưa được kiểm độc lập trong lần làm slide.

**Thông điệp:** v2 giới hạn phạm vi sửa theo mã câu; trong mẫu ghi nhận 0 câu đúng thành sai, nhưng vẫn còn lỗi lọt qua.

# Chatbot chuyển ý định thành hành động có giới hạn

**Mẫu:** Người dùng thường nhắc cùng một câu hỏi để yêu cầu những việc khác nhau: “Cho xem đáp án câu 5”, “Kiểm đáp án câu 5”, “Sửa đáp án câu 5” và “Đừng đổi câu 5” có từ khóa gần nhau nhưng mục tiêu khác nhau.

**Quyết định:** ngôn ngữ → ý định có cấu trúc → thư viện chức năng được phép → kiểm phiên bản/trạng thái/quyền → xác nhận khi thao tác yêu cầu → gọi chức năng có sẵn → hiện kết quả quan sát được.

**Ví dụ:** “Sửa đáp án câu 5 thành B” không biến thành một thay đổi cho tới khi ứng dụng kiểm đúng đề/phiên bản và người dùng xác nhận theo quy định.

**Đánh giá:** 197 tình huống kiểm thử dùng ý định kỳ vọng có sẵn, chưa gọi model. Pha gọi thật ngày 27/11: 8 lần tới dịch vụ AI; 4 tác vụ thành công, 1 lỗi sản phẩm sửa sau đó, 2 ca bị loại do bộ kiểm thử, 1 hết giờ; chưa sinh/duyệt/xuất đề thật.

**Thông điệp:** Hệ thống cần chứng minh đã hiểu, được phép làm và thật sự làm xong — ba điều khác nhau.

# 65/66 là kết quả trên ba đề Toán thử nghiệm

**Haiku 5.5, v2 song song sau sửa:** 3 lượt × 22 câu = 66 câu. Đây là số câu được báo cáo đúng, không phải số đề hay tỷ lệ bảo đảm cho người dùng.

| Tiêu chí theo thứ tự ưu tiên | Kết quả được báo cáo |
| --- | --- |
| Cổng bắt buộc: đúng cấu trúc và có PDF | 3/3 lượt song song v2 hoàn tất; lượt nhãn 101 chạy tiếp từ bản lưu |
| Độ đúng theo báo cáo | 65/66 câu (~98,5%); chưa chấm lại độc lập |
| Câu đúng bị sửa thành sai | 0 ghi nhận trong 6 lượt v2 (3 tuần tự + 3 song song) |
| Lỗi lọt qua / báo nhầm | Song song: 1 câu sai không bị cờ; 0 câu đúng bị báo nhầm |

**Lưu ý cách chấm:** báo cáo chưa nêu rõ quy tắc chấm từng ý đúng/sai, phạm vi tiêu chí “đúng” hoặc người gán nhãn.

**Thông điệp:** 0 câu bị sửa hỏng và 0 cảnh báo nhầm vẫn không có nghĩa đề hết lỗi.

# Trong mẫu v2, song song nhanh hơn 16,8%

| Cấu hình Haiku 5.5 | Đúng / 66 | Giây / lượt | Token / lượt |
| --- | ---: | ---: | ---: |
| Một lượt sinh — mốc lịch sử | 50 | 93,3 ± 17,9 | 9.792 ± 228 |
| v2 tuần tự + sửa | 65 | 223,8 ± 38,7 | ≥ 144.887 |
| v2 song song + sửa | 65 | 186,2 ± 28,1 | 161.344 ± 14.327 |

Mỗi lượt có 22 câu, đo tới PDF, chưa gồm thời gian giáo viên duyệt. Token là đơn vị xử lý văn bản của model, không phải hóa đơn.

So với mốc lịch sử, v2 song song ghi nhận khoảng 2× thời gian và 16,5× token. Các điều kiện đã thay đổi; không tách riêng tác dụng của từng cải tiến.

**Thông điệp:** Song song giảm thời gian trong mẫu; chất lượng cao hơn vẫn đánh đổi lượng xử lý.

# Tìm nguồn tốt hơn chưa chứng minh toàn luồng tốt hơn

**Bài thử tìm nguồn E-R4:** 12 lượt = 2 bộ đề × 3 lượt × 2 nhánh tắt/bật. Bài thử này khác bộ ba đề Toán dùng để tính 65/66.

- 3/12 lượt tạo được TEX (mã nguồn để tạo PDF), đều ở bộ đề thứ nhất: 2 tắt, 1 bật; chỉ 1 cặp hoàn tất cả hai nhánh.
- Báo cáo không ghi nhận PDF biên dịch thành công; chưa mở biên nhận từng lượt để biết lượt nào thật sự tới bước biên dịch.
- 6/9 lượt thất bại được báo cáo là lỗi định dạng đáp án Solver P3.
- Dùng nguồn tìm được để hỗ trợ soạn (RAG) thêm khoảng 21,3k token ở lượt soạn đầu tiên; có thông tin nguồn không chứng minh đáp án đúng.

**Thông điệp:** Kết quả truy xuất, hoàn tất PDF và chất lượng học thuật cần được đánh giá riêng.

# Bằng chứng cần có trước khi nói “sẵn sàng dùng”

- **Đề và nguồn:** chạy lại toàn luồng tới PDF trên nhiều môn, có nhãn chấm độc lập và lưu cả thất bại vào mẫu số.
- **Đa dạng:** trên cùng ma trận, so sánh gốc / biến đổi theo luật / LLM / kết hợp; đo họ suy luận, độ đúng, gần trùng và thời gian sửa của giáo viên.
- **Chat:** thử với giáo viên mới và cách nói tự do; đo ý định đúng, xác nhận an toàn, hoàn tất tác vụ và thời gian thực.
- **Đầu vào:** kiểm độ đầy đủ với PDF quét, DOCX có bảng/công thức, ảnh cắt mép và ma trận xung đột; nêu rõ lúc nào cần làm rõ hoặc dừng.

**Thông điệp:** Nhiều vòng thử là bằng chứng của quá trình cải tiến; chất lượng chỉ được chứng minh khi phép đo đúng câu hỏi và đúng mẫu số.

# CT không làm AI không thể sai — CT cho biết cần kiểm điều gì

**Pattern Recognition:** tìm cấu trúc câu/đề lặp lại.  
**Abstraction:** giữ các trường cần thiết, bỏ nhiễu có kiểm soát.  
**Decomposition:** tách nhập liệu, tìm nguồn, soạn, giải, rà soát và duyệt.  
**Algorithmic Design:** quy định thứ tự, điều kiện chuyển bước, sửa và dừng.

**Kết luận:** ASTRA biến lời yêu cầu thành quy trình có thể lần theo và có điểm dừng. Bằng chứng hiện tại cho thấy một số cấu hình cải thiện trên mẫu hẹp; giáo viên vẫn giữ quyền quyết định cuối.
