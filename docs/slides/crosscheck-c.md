# Cross-check Phần C — góc nhìn giáo viên

Ngày 01/12/2026. Đọc [ASTRA-CT-part-c.md](ASTRA-CT-part-c.md), đủ C1–C4. Bản được nhận xét có SHA-256 `f86128d15180a742a8690bbf3b644db7e578913c595bf1d468b7a3c342395f20`. Chỉ viết báo cáo này; không sửa Phần C.

**Kết luận:** Mạch bản in → biến thể câu hỏi → tách vai trò → sửa có mục tiêu đã theo được. Các phép tính minh họa và số liệu v1/v2 khớp nguồn đối chiếu. Cần sửa câu kết so sánh v1/v2 trước khi dùng bản cuối; đồng thời làm đủ ví dụ C3 và giải nghĩa các thuật ngữ còn cản người nghe. Đây là review cách hiểu và phạm vi bằng chứng, không phải nghiệm thu chất lượng đề.

## Các điểm cần sửa

### 1. Ưu tiên cao — C4 còn một kết luận so sánh mạnh hơn bằng chứng

**Vị trí:** C4, dòng 53 và 72–74. Câu chốt “Vòng sửa có mục tiêu đã tốt hơn vòng sửa rộng trên bộ thử hẹp” vẫn có thể khiến giáo viên hiểu đây là phép đối chứng giữ nguyên điều kiện, chỉ thay cách sửa.

Các số lịch sử v1 và trước/sau v2 có trong báo cáo, nhưng chưa đủ để tách tác dụng riêng của vòng sửa khỏi các thay đổi hợp đồng, prompt và đường chạy. Nhãn “bộ thử hẹp” chỉ giới hạn phạm vi, chưa giải quyết điều kiện so sánh. Không nên suy từ hai hàng v2 rằng chạy song song làm AI giỏi Toán hơn.

**Câu thay đề nghị:** “Báo cáo v2 ghi số câu được ghi nhận đúng tăng 55→65/66 khi chạy tuần tự và 63→65/66 khi chạy song song. Các lượt v1 lịch sử từng giảm sau sửa. Đây chưa phải đối chứng giữ nguyên mọi điều kiện để kết luận riêng cách sửa mới tốt hơn.” Mục đích C4 nên nói “giải thích thiết kế sửa có mục tiêu và kết quả được báo cáo”, thay cho khẳng định đã giải quyết nhược điểm.

**Căn cứ:** [review-evidence.md, E8 và bảng số liệu](review-evidence.md); [ASTRA-CT-agent-evidence.md, §2](ASTRA-CT-agent-evidence.md).

### 2. Ưu tiên vừa — C4 cần nói rõ mẫu số, thời điểm đánh dấu và người chấm

**Vị trí:** C4, dòng 63–72. Các giá trị khớp nguồn: tuần tự v2 55→65/66, song song v2 63→65/66; v1 Haiku 5.5 lần lượt 58→52/66 và 54→46/66. 65/66 làm tròn thành 98,5% là đúng.

Nên đặt ngay trên bảng: **“Mỗi cách chạy: 3 lượt có nhãn 101/202/303 × 22 câu = 66 lần xuất hiện câu hỏi, cùng nhóm nguyên hàm/tích phân; số liệu do báo cáo ghi nhận.”** Không hiểu thành 66 nhiệm vụ giáo viên độc lập hoặc cộng thành 132 họ câu độc lập.

- Đổi “Sai bị cờ” thành “Câu sai còn lại được đánh dấu”: giải thích `0/1` là còn một câu sai nhưng hệ thống không chỉ ra câu đó.
- Đổi “Đúng bị cờ (FP)” thành “Câu đúng vẫn bị yêu cầu xem lại”: 2 câu ở tuần tự, 0 câu ở song song. Giữ đây là số câu, không tự biến thành tỷ lệ khi chưa nói rõ mẫu số/thời điểm.
- Giải thích “thoái hóa” là “câu trước đúng, sau sửa thành sai”.
- Thêm: **“Cách gán nhãn đúng và biên nhận gốc chưa được kiểm độc lập trong bài này.”** “Chưa có nghiên cứu giáo viên” hiện tại chưa nói rõ giới hạn chấm điểm này. Nếu nói về khả năng thành công ngay lần đầu, phải nhắc hai lượt nhãn 101 đã được chạy tiếp từ điểm lưu.

### 3. Ưu tiên vừa — C3 chưa có ví dụ đủ để hiểu “đáp án C”

**Vị trí:** C3, dòng 45. Chỉ cho `f(x)=2x²` chưa cho biết hỏi đạo hàm, tiếp tuyến hay giá trị hàm; bốn lựa chọn cũng chưa hiện. Giáo viên chưa thể biết C nghĩa là gì hoặc bộ giải thực sự nhìn thấy gì.

**Ví dụ tự tạo có thể dùng:** “Cho f(x)=2x². Tính f′(2). A. 2; B. 4; C. 8; D. 16.” Bộ soạn lưu đáp án C; bộ giải thử chỉ thấy đề và bốn lựa chọn, không thấy đáp án đánh dấu hoặc lời giải của bộ soạn. Sau đó mới đối chiếu hai kết quả. Ghi rõ đây là minh họa, chưa phải đầu ra ASTRA đã quan sát.

Nói ngay khi giới thiệu vai trò: “bộ soạn, bộ giải thử và bộ rà soát đều là nhiệm vụ do AI thực hiện”. “Giải độc lập” ở đây là không được xem đáp án bộ soạn, chưa phải chuyên gia độc lập xác nhận. Cảnh báo các vai trò cùng họ model có thể cùng sai nên được giữ.

### 4. Ưu tiên vừa — C1–C4 còn nhiều từ nội bộ dù tiêu đề dễ hiểu

**Vị trí:** C1 dòng 7, 13, 15; C2 dòng 21, 29–33; C3 dòng 43–49; C4 dòng 53–72.

| Cách gọi hiện tại | Cách nói trước với giáo viên |
| --- | --- |
| mutation | biến đổi câu theo luật; nêu rõ đang đổi số hay đổi điều kiện |
| augmentation, LLM | nhờ mô hình AI tạo văn bản gợi ý thêm cách hỏi |
| permutation, remap khóa | thứ tự mới đã lưu; chuyển đáp án đúng theo thứ tự ấy |
| Solver mù | bộ giải thử không được xem đáp án của bộ soạn |
| mutation harness, benchmark | bộ chạy thử biến đổi câu; bộ thử có tiêu chí chấm |
| vấp hợp đồng P3 | trả thiếu/sai cấu trúc yêu cầu của Phần III, phần trả lời ngắn; tách với giải sai nội dung |
| ID, bị cờ, delta chi phí | mã câu, được đánh dấu cần xem lại, chi phí tăng thêm |
| tuần tự / song song | làm các việc lần lượt / làm đồng thời những việc không phải chờ nhau |

Có thể giữ tên kỹ thuật trong ghi chú. Các tên model là nhãn được báo cáo qua dịch vụ trung gian, chưa được xác minh độc lập; không dùng tên làm bằng chứng xếp hạng. C3 đã ghi đúng rằng không có đối chứng Haiku–Opus trong benchmark v2; không cần biến câu này thành điểm nhấn cho người nghe chưa biết các tên đó.

### 5. Ưu tiên vừa — C1 định nghĩa đổi tham số nhưng ví dụ đang đổi ba thứ khác nhau

**Vị trí:** C1 dòng 7, 11–17; C2 dòng 29. Phân biệt bản in với nội dung đã đúng. Tuy nhiên, “mutation — đổi tham số” chưa khớp hoàn toàn ví dụ: số bóng giữ nguyên, còn câu hỏi hoặc điều kiện rút thay đổi.

Ví dụ bốc bóng hiện tại tính đúng: có hoàn lại, cả hai đỏ = 9/25; ít nhất một xanh = 16/25; không hoàn lại, cả hai đỏ = 3/10. Nên tách nhãn trực quan:

- **Đổi bản in:** đổi vị trí câu/lựa chọn; giữ nguyên bài toán.
- **Đổi cách trình bày:** cùng câu hỏi và điều kiện, biểu diễn bằng cây xác suất; giữ đáp án tương ứng.
- **Đổi yêu cầu/điều kiện:** hỏi biến cố đối hoặc bỏ hoàn lại; phải tính và kiểm lại đáp án.

Nếu giữ định nghĩa hẹp “đổi tham số”, cần thêm một ví dụ thực sự đổi số; nếu dùng định nghĩa rộng, gọi rõ “biến đổi theo luật”. Chưa tự tính mỗi biến thể là một họ suy luận mới. “Họ” nên được giải thích là nhóm câu dùng cùng bước suy luận chính, với tiêu chí phân loại còn cần đánh giá. Cây xác suất tự nó không chứng minh có thêm họ mới.

C2 bản được đọc đã ghi rõ bốc bóng là dữ kiện giả lập, giữ điều kiện có hoàn lại và tách trường hợp dùng số liệu thật; không còn vấn đề đánh đồng ví dụ tự tạo với nguồn công bố. Khi vẽ cây, ghi rõ cây đang trả lời “cả hai đỏ” hay “ít nhất một xanh” để giữ đúng 9/25 hoặc 16/25.

### 6. Ưu tiên vừa — C2 cần tách kiểm kê nguồn khỏi chất lượng câu hỏi và trạng thái triển khai

**Vị trí:** C2 dòng 25–33. 122 ngữ liệu, 385 chuỗi số liệu và 123 bài học là ba đơn vị khác nhau. Chúng không tạo thành phép trước/sau cùng mẫu số. 378 chuỗi được xác minh chưa có nghĩa 378 câu AI tạo được chấm đúng.

Nên ghi chủ sở hữu và mốc của các số: **“Kiểm kê Lecturing, mốc 23/11: 378/385 chuỗi đã xác minh; 65/123 bài còn thiếu chuỗi. Đây là kiểm kê nguồn, chưa đo chất lượng câu hỏi mở rộng.”** Đưa cặp 8/122 và 114 về ghi chú nếu không còn chỗ giải thích đơn vị; không trình bày thành mức tăng chất lượng của ASTRA.

Câu “Thiết kế vẫn chờ duyệt” cũng nên giới hạn vào tài liệu/hướng mở rộng được dẫn. [Bằng chứng đầu vào](ASTRA-CT-input-evidence.md) ghi nhận chính sách chọn nguồn đã có phần nối vào luồng làm việc; điều đó khác với việc đã có phép đo chất lượng câu do LLM mở rộng. Dùng nhãn “hướng mở rộng chưa có kết quả thử so sánh” sẽ tránh gom cả hai thành một trạng thái.

## Những phần nên giữ

- C1 gọi đúng Lecturing là nơi có mã xáo trộn và không nhận đó là hệ biến đổi ngữ nghĩa ASTRA đã hoàn tất. Tuy vậy, “đã có đường kiểm an toàn” nên thu hẹp thành “đã có mã lưu ánh xạ và chuyển đáp án” để không nghe như đã đo độ tương đương cho học sinh.
- C2 giữ nguồn và dữ kiện, tách nội dung tự tạo, nói rõ chưa có kết quả chứng minh đa dạng/đúng hơn.
- C4 giải thích đúng rằng chuyển sang bộ giải khi chưa rõ lỗi không phải bằng chứng bộ giải gây lỗi. Giữ giới hạn tối đa một lượt sửa nội dung và ví dụ hai lựa chọn cùng giá trị.
- Giữ câu còn một lỗi không bị phát hiện ở mỗi cấu hình, cùng giới hạn không có bảo đảm chung. Giữ quyết định chưa đưa chênh lệch chi phí/thời gian chưa đối soát vào so sánh.

## Phạm vi xác minh

Đã đọc đủ bốn slide, đối chiếu [bằng chứng agent](ASTRA-CT-agent-evidence.md), [bằng chứng đầu vào](ASTRA-CT-input-evidence.md), [review bằng chứng](review-evidence.md) và [review giáo viên](review-teacher.md); tính lại ba xác suất minh họa và phép làm tròn 65/66. Không chạy ASTRA/model, không kiểm nội dung đề thật, không mở biên nhận thí nghiệm gốc và không nghiệm thu lại model hoặc số liệu nguồn. Các kết quả thực nghiệm được nêu là số liệu báo cáo. Chỉ tạo `docs/slides/crosscheck-c.md`; các câu thay thế trên là đề nghị biên tập.
