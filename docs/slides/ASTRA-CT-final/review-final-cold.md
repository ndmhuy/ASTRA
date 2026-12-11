# Cold review cuối — đóng trên nguồn mới nhất

Ngày: 2026-12-01. Chỉ đọc lại `docs/slides/ASTRA-CT-final/ASTRA-CT-slides.md`; không mở bản nháp, ghi chú, review khác, lịch sử repo hoặc hồ sơ chứng cứ. Góc nhìn: giáo viên không chuyên kỹ thuật, lần đầu biết ASTRA.

**FINAL PASS cho phần giải thích và khả năng hiểu đúng thông điệp. Không còn blocker truyền đạt quan trọng; không yêu cầu sửa thêm để đóng cold read.** Những điều chưa biết về chứng cứ đã được nêu đúng là chưa biết, không phải được thay bằng một quy tắc chấm tự suy ra. PASS này không xác nhận độ chính xác của các kết quả báo cáo hay việc ứng dụng sẵn sàng dùng.

## Giáo viên có thể hiểu được điều gì?

ASTRA là ứng dụng nhóm xây dựng để hỗ trợ soạn và kiểm tra đề. Tôi đưa lời nhờ, môn/lớp/chủ đề và cấu trúc mong muốn; ma trận, tài liệu và thời lượng có thể bổ sung. Không tải tệp vẫn có đường đi bằng yêu cầu rõ và kho nguồn sẵn có. Thiếu căn cứ cần thiết hoặc chưa rõ phạm vi thì hỏi lại trước khi soạn.

Tôi nhận bản đề học sinh, đáp án/lời giải/nguồn cho giáo viên và các nhận xét cần xem lại, nối bằng mã câu/ý. Tôi kiểm tra rồi quyết định dùng hoặc xuất. Phạm vi môn/định dạng dự kiến rộng hơn phạm vi đã đo; lịch sử Lecturing là bài học tham khảo, không được tính thành kết quả chạy ASTRA.

Các quyết định thiết kế có lý do đủ rõ: giữ mã để tránh nối nhầm; tách người giải khỏi đáp án người soạn để kiểm tra độc lập hơn; giới hạn phạm vi sửa; dừng khi chưa đủ căn cứ. Slide cũng nói các vai vẫn có thể cùng sai, một lượt sửa chưa chứng minh tối ưu và thay nhiều yếu tố nên chưa tách được tác động riêng của cách sửa.

## Tôi hiểu các số và các sửa đổi cuối như sau

- **65/66:** ba lượt × 22 câu, v2 song song sau sửa; 65 câu được ghi nhận đúng theo nhãn trong báo cáo nhóm, chưa chấm lại độc lập. Vẫn có một câu sai không bị gắn cờ. Đây không phải số đề đạt và không phải tỷ lệ bảo đảm cho người dùng.
- **3/3 tới PDF:** thuộc ba lượt song song v2; slide chỉ rõ lượt nhãn 101 chạy tiếp từ bản lưu. Không kể lại thành ba lượt đều chạy liền mạch từ đầu.
- **3/12 tới TEX:** thuộc bài thử bật/tắt tìm nguồn khác với bộ tính 65/66. TEX là mã nguồn để tạo PDF, chưa phải PDF thành công. Chỉ có một cặp hoàn tất hai nhánh; không đủ để kết luận bật tìm nguồn làm toàn luồng tốt hơn hoặc kém hơn.
- **v1 và v2:** v1 giải thêm rồi gộp cảnh báo; v2 sửa theo mã câu. Không mô tả v1 là viết lại rộng cả đề, cũng không lấy sự giảm nhãn đúng của v1 làm bằng chứng rằng nội dung câu đã bị viết hỏng.
- **Xác nhận thao tác:** luồng chat yêu cầu xác nhận khi thao tác đó yêu cầu; ví dụ sửa đáp án kiểm đúng đề/phiên bản và xác nhận theo quy định. Không suy ra mọi hành động ghi đều có cùng một bước xác nhận.
- **Thời gian và token:** đã tách khỏi slide chất lượng; thời gian tới PDF chưa gồm giáo viên duyệt, token không phải hóa đơn. So sánh với mốc lịch sử không cô lập từng cải tiến.

## Chưa biết về chứng cứ khác với chưa giải thích rõ

| Điểm | Điều nguồn hiện tại nói rõ | Phán quyết cold read |
| --- | --- | --- |
| Quy tắc chấm từng ý đúng/sai trong 65/66 | Nhãn lấy từ báo cáo nhóm; chưa có hồ sơ để kiểm lại quy tắc chấm từng ý. | **Giới hạn chứng cứ đã công bố, không còn blocker giải thích.** Tôi không tự bổ sung quy tắc phải đúng cả bốn ý, cách tính điểm hay tiêu chí gồm cả lời giải. |
| PDF ở bài thử E-R4 | Báo cáo không ghi nhận PDF biên dịch thành công; chưa kiểm biên nhận từng lượt để biết lượt nào tới bước biên dịch. | **Chưa xác minh**, không đồng nghĩa đã xác minh 0/12 lần biên dịch thành công. Lời giải thích hiện tại đủ rõ. |
| Model và dữ liệu nguồn | Model được giới thiệu bằng nhãn proxy theo báo cáo; phần kho Lecturing nói rõ 304 chuỗi chỉ trích xuất tự động, chưa người duyệt. | Không biến nhãn model thành xác nhận độc lập, hoặc trạng thái kiểm kê thành chất lượng câu hỏi. Không cần bịa thêm chứng cứ để đóng bài trình bày. |
| Độ đúng, độ đa dạng và khả năng dùng rộng | Slide giới hạn mẫu Toán, nêu việc cần thử tiếp và giữ quyết định cuối cho giáo viên. | Không đọc thành đã nghiệm thu mọi môn, loại tệp hay cách tạo biến thể. Đây là giới hạn kết luận, không phải lỗi truyền đạt chưa sửa. |

Các thuật ngữ còn lại như `Curriculum Precision`, `Solver P3` và tên kiểu dữ liệu có thể được diễn giải thêm khi nói, nhưng không ngăn hiểu mạch chính. Không mở lại chúng thành blocker hoặc yêu cầu mở rộng deck.

## Giới hạn của việc đóng review

Chỉ đánh giá cách giải thích trong nguồn Markdown. Không mở hồ sơ chấm chi tiết, biên nhận chạy, mã nguồn, PDF hay ứng dụng để xác minh; không kiểm bố cục bản dựng hoặc tốc độ trình bày. Vì vậy, **đóng cold read không đóng thay audit chứng cứ và không chứng nhận sản phẩm**. Nếu chứng cứ sau này làm thay đổi số liệu hoặc cách hiểu, slide phải phản ánh kết quả đó; hiện không có lý do từ cold read để điền phần chưa biết bằng một rubric tưởng tượng.
