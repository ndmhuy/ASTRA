# Final CT review — ASTRA

01/12/2026. Đối tượng: [ASTRA-CT-slides.md](/Users/huynguyen/Lecturing_Source/docs/slides/ASTRA-CT-final/ASTRA-CT-slides.md) và [ghi chú người nói](/Users/huynguyen/Lecturing_Source/docs/slides/ASTRA-CT-final/ASTRA-CT-speaker-notes.md). Số dưới đây tính theo **18 slide nội dung, không tính bìa**.

**Kết luận: PASS — đủ rõ để chốt về nội dung CT và mạch giải thích. Không còn khoảng trống trọng yếu cần sửa.** Deck giải thích được quyết định thiết kế và phương án thay thế; bốn trụ thể hiện bằng ví dụ và quy tắc cụ thể. Không cần thêm slide hoặc thêm đoạn giới hạn.

## Bốn trụ và yêu cầu của giảng viên

| Nội dung | Slide | Kết luận |
| --- | --- | --- |
| Bài toán bằng ngôn ngữ con người | 01 | Có bốn dòng nêu nhu cầu, khó khăn, việc cần giải và đầu ra để giáo viên quyết định. |
| Ví dụ input/output tương ứng | 02 | Cùng mã câu nối đề học sinh với khóa/lời giải; ví dụ đạo hàm cho kết quả 8, đáp án C. |
| Đặc tả hình thức | 03 | Có tên/kiểu dữ liệu input/output, giải thích kiểu và phân biệt gói đề ứng viên với bước duyệt. |
| Pattern Recognition | 05 | Cấu trúc đề lặp và hai câu đạo hàm chỉ rõ phần chung/phần đổi. Câu “mỗi đề luôn có…” đủ chủ thể + tần suất + động từ + đối tượng, giới hạn trong khung đang xét. |
| Abstraction | 03/05 | Nêu trường được giữ và chi tiết tạm gác theo mục đích kiểm cấu trúc; giải và review vẫn giữ nội dung đầy đủ. |
| Decomposition | 06/11 | Chia theo công việc, có bàn giao; tách Composer/Solver được giải thích bằng trách nhiệm và ranh giới thông tin. |
| Algorithmic Design | 06/12/13 | Có thứ tự, điều kiện dừng trước soạn, nhánh sửa theo câu, giới hạn một lượt và kiểm trạng thái/xác nhận trước hành động ghi. |

Điểm quan trọng là các nhãn CT đã gắn với việc giải bài toán: mẫu cấu trúc dẫn tới mô hình chung; mô hình giữ mã câu để kiểm và sửa đúng vị trí; phân rã vai trò tạo các phép kiểm riêng; thuật toán nối trách nhiệm với điều kiện chuyển bước và dừng.

## Quyết định so với phương án thay thế

- **Slide 07:** đọc/kiểm nhiều bước giúp nhận ra phần chưa đủ căn cứ, thay vì coi có phản hồi hoặc có chỉ mục là đã hiểu đủ.
- **Slide 08:** đã nói rõ tìm theo chủ đề để giáo viên không phải biết trước nhãn môn/lớp và đưa nguồn phù hợp cho câu đang soạn. Bảng so sánh cho thấy lợi ích cụ thể của lựa chọn này.
- **Slide 09–10:** phân biệt xáo trộn bản in với biến đổi nội dung; giải thích dùng LLM đề xuất để giảm việc viết trước mọi mẫu, đồng thời giữ luật, nguồn và lời giải độc lập làm phép kiểm.
- **Slide 11:** tiêu đề “Tách vai trò để kiểm tra độc lập hơn” khớp lập luận về nguy cơ tự kiểm cùng một giả định. Model được trình bày đúng vai trò cấu hình đã dùng, không thay cho lý do thiết kế.
- **Slide 12:** sửa theo mã câu được đối chiếu với sửa rộng; nhánh xử lý và giới hạn một lượt rõ. Takeaway mới mô tả phạm vi sửa và kết quả quan sát, không quy toàn bộ cải thiện cho riêng một thay đổi.
- **Slide 13:** các câu gần từ khóa nhưng khác mục tiêu giải thích được vì sao phải diễn giải ý định rồi kiểm trạng thái/quyền trước hành động.
- **Slide 14–15:** tách chất lượng khỏi thời gian/token giúp đọc đúng mẫu số 66 câu và đánh đổi tài nguyên. Mức giảm thời gian 16,8% khớp 223,8 xuống 186,2 giây; thời gian giáo viên duyệt được phân biệt rõ.

## Chốt bàn giao

Đã đọc lại nguồn sau cả bốn sửa CT: giải thích nối nguồn với bước soạn ở 08; chỉnh tiêu đề/lập luận model ở 11; sửa kết luận về tác dụng sửa theo câu ở 12; và đồng bộ notes. Ghi chú người nói hiện có đủ mục 01–18, khớp deck sau khi tách slide chất lượng và thời gian. Các sửa cho người đọc mới cũng đã làm rõ mã câu/ý, thuật ngữ và đường xử lý khi không tải tệp.

Mục đích mỗi slide nhận ra được từ tiêu đề và nội dung; các thông điệp chốt hỗ trợ cùng một mạch bài toán → quyết định CT → phép đo. **Đóng review: không còn vấn đề CT/clarity trọng yếu.**

**Không đề nghị sửa thêm về CT/clarity.** Review chỉ ghi vào tệp này; không chỉnh slide hoặc notes.
