## Slide C1 — Đa dạng bản in khác với đổi cách suy luận

**Mục đích:** Phân biệt việc tạo nhiều bản in của cùng một đề với việc tạo câu hỏi có cách suy luận mới.

**Tiêu đề chiếu:** **Đa dạng bản in khác với đổi cách suy luận**

**Mẫu → quyết định:** Mẫu đã có trong mã là: khi phát nhiều mã đề, nội dung và đáp án gốc phải được giữ đúng, còn thứ tự câu và lựa chọn có thể đổi. Vì vậy, Lecturing dùng xáo trộn có lưu ánh xạ câu và đáp án. Biến đổi câu hỏi theo quy tắc (mutation) — đổi tham số rồi tính lại toàn bộ câu — chỉ là hướng nghiên cứu tiếp theo.

**Mẫu S + tần suất + V + O (đã có):** `Bộ tạo bản in | mỗi mã đề | xáo trộn | thứ tự lựa chọn và câu trong từng phần, rồi lưu ánh xạ đáp án.`

**Ví dụ đề xuất (không phải câu ASTRA đã quan sát):** Cùng đề `3 bóng đỏ, 2 bóng xanh; rút 2 lần có hoàn lại`: (1) **đổi thứ tự bản in** A–D hoặc thứ tự câu — nội dung, sự kiện và đáp án giữ nguyên; khóa đổi theo ánh xạ; (2) **đổi cách trình bày** lời văn thành cây xác suất — sự kiện “cả hai đỏ” và đáp án `9/25` giữ nguyên, đây không tự tạo họ suy luận mới; (3) **đổi sự kiện được hỏi** thành “ít nhất một lần xanh” — đáp án `16/25`; hoặc (4) **đổi điều kiện** sang không hoàn lại rồi hỏi cả hai đỏ — đáp án `(3/5) × (2/4) = 3/10`. Hai mục (3)–(4) đổi nội dung/điều kiện nên chỉ hợp lệ nếu mục tiêu của ô kế hoạch cho phép.

**Cách kiểm đáp án/khóa:** Với câu đổi sự kiện/điều kiện, chương trình tính lại từ dữ kiện, kiểm chỉ có một phương án đúng, rồi một bộ giải AI thử độc lập đối chiếu với khóa đã tính. Với đổi trình bày, kiểm cây xác suất tương đương biểu thức gốc. Với xáo trộn bản in, remap khóa bằng ánh xạ đã lưu.

**Bằng chứng / giới hạn:** `Grading_Tools/exam_generator/variant_shuffle.py:1-24,149-171`; các mốc `42ddfce18`, `5491a490b`, `858635e67`. Đây là bằng chứng về xáo trộn có kiểm soát và có thể tái lập. Không có benchmark về độ mới, tỷ lệ gần trùng, thời gian giáo viên hay kết quả học tập; ASTRA chưa có mutation harness.

**Thông điệp chốt:** Đã có mã lưu ánh xạ để chuyển đáp án theo thứ tự mới; biến đổi ngữ nghĩa cần được đánh giá riêng trước khi gọi là tính năng.

## Slide C2 — AI gợi ý cách hỏi khác, nguồn vẫn phải đúng

**Mục đích:** Giải thích cách AI có thể gợi ý thêm câu dựa trên nguồn, còn nguồn và phép tính giữ vai trò kiểm chứng.

**Tiêu đề chiếu:** **AI gợi ý cách hỏi khác, nguồn vẫn phải đúng**

**Mẫu → quyết định:** Quy tắc thiết kế của Lecturing là: với nội dung cần nguồn thật, mỗi biến thể giữ nguyên dữ liệu gốc, vị trí nguồn và quyền sử dụng; chương trình tính lại các đại lượng dẫn xuất. Vì vậy, chọn nguồn trước, gắn nhãn nội dung do AI tạo, và báo thiếu khi chưa có dữ liệu thay vì bịa số. Đây là chính sách nguồn/luồng xử lý, chưa phải kết quả đo chất lượng câu hỏi được bổ sung.

**Mẫu S + tần suất + V + O (quy tắc thiết kế, chưa đo):** `Nguồn thật | trong mỗi biến thể | giữ | số liệu, vị trí nguồn và thông tin quyền sử dụng.`

**Ví dụ đề xuất (không phải câu ASTRA đã quan sát):** Dùng dữ kiện giả lập `3 bóng đỏ, 2 bóng xanh`, rút 2 lần **có hoàn lại**. AI có thể đề xuất hỏi “ít nhất một lần xanh” thay cho “cả hai đỏ” (đổi sự kiện, đáp án `16/25`), hoặc trình bày cùng câu bằng cây xác suất (đổi cách nhìn, đáp án vẫn `9/25`). Chương trình tính đáp án, kiểm chỉ có một phương án đúng, rồi bộ giải AI thử đối chiếu với khóa. Đây là ví dụ tổng hợp, không phải dữ liệu thật. Khi câu dựa trên số liệu có nguồn thật, giữ nguồn/vị trí và không thêm số ngoài nguồn; thiếu chuỗi thì báo thiếu.

**Bằng chứng / giới hạn:** `docs/plans/DESIGN-2026-11-23-passage-source.md:1-3,25-40,49-55,79-92`; các mốc `ed2e684bc` và `de6a277a0`; `docs/plans/CHECKPOINT-2026-11-23-subagent-sweep.md:4-5`. Kiểm kê kho Địa của Lecturing ghi 122 ngữ liệu, 8 có nguồn thật, 114 là số liệu tự viết; bản kiểm kê sau ghi 385 chuỗi, 378 đã xác minh, còn thiếu chuỗi cho 65/123 bài. Đây là số đo tình trạng kho Lecturing, không phải dữ liệu ASTRA hay điểm chất lượng câu hỏi. Có chính sách chọn nguồn và một phần đường xử lý được nối; chưa có benchmark chất lượng/đa dạng cho câu hỏi LLM tạo.

**Thông điệp chốt:** Gợi ý thêm câu có thể mở rộng cách trình bày; chưa có bằng chứng rằng AI tạo được câu hỏi đa dạng và đúng hơn.

## Slide C3 — Chọn công cụ theo việc, tách vai trò

**Mục đích:** Nói rõ vì sao ASTRA dùng nhiều vai trò và chọn model theo việc cụ thể, thay vì xếp hạng thương hiệu.

**Tiêu đề chiếu:** **Chọn công cụ theo việc, tách vai trò**

**Mẫu → quyết định:** Mẫu quen thuộc của ra đề là: lập yêu cầu → soạn câu → giải thử độc lập → rà soát → giáo viên duyệt. Vì các vai trò AI vẫn có thể cùng sai, quyết định là tách nhiệm vụ và phần thông tin được nhận: kiểm tra tự động giữ số lượng/cấu trúc; một vai trò AI soạn câu, một vai trò AI giải thử, và một vai trò AI rà soát các điểm cần xem lại; giáo viên duyệt cuối. Các vai trò không nhất thiết dùng model/provider khác nhau.

**Mẫu S + tần suất + V + O (đã có trong luồng Toán):** `Bộ giải thử AI | sau mỗi lượt soạn phần | giải | đề và lựa chọn, không nhận đáp án của AI soạn câu.`

**Ví dụ:** Vai trò AI soạn câu tạo câu: “Cho `f(x)=2x²`. Tính `f′(2)`. A. 2; B. 4; C. 8; D. 16.” Đáp án là C vì `f′(x)=4x`, nên `f′(2)=8`. Vai trò AI giải thử nhận đề và bốn lựa chọn nhưng không nhận đáp án C/khóa của vai trò soạn. “Giải mù” ở đây chỉ có nghĩa là không thấy khóa của người soạn; không có nghĩa mù với đề bài. Kiểm tra tự động đối chiếu hai kết quả; giáo viên vẫn duyệt cuối. Soạn câu, giải thử và rà soát đều là nhiệm vụ AI, không phải người thật.

**Bằng chứng / giới hạn:** `ASTRA_Trial_and_Success_Report.md:203-221,275-297`; `docs/mvp-plan.md:106-151`; kiểm ranh giới Solver tại ASTRA `eba77d0` và commit sửa `1eb9c71`. Thăm dò được báo cáo ghi một số lỗi định dạng P3 của Haiku 4.5 và hai lỗi cấu trúc ở hai ca của Sonnet 4.6; Haiku 5.5 sau đó được dùng cho benchmark v2 sau tiền kiểm. Đây là lựa chọn cho các phép thử đã ghi, không phải xếp hạng năng lực: **Opus không được thử trong benchmark v2**, và không có phép so sánh trực tiếp Haiku–Opus.

**Thông điệp chốt:** Mỗi vai trò AI nhận một việc có giới hạn; kết quả thử không chứng minh một tên model tốt nhất.

## Slide C4 — Sửa đúng câu, đúng tác nhân, rồi dừng

**Mục đích:** Giải thích cách vòng sửa theo từng câu v2 định tuyến lỗi và giới hạn số lần sửa.

**Tiêu đề chiếu:** **Sửa theo từng câu, giới hạn một lượt**

**Mẫu → quyết định:** N7 mô tả vòng v1 lịch sử là chạy lại rộng và gộp các cảnh báo; trong bộ thử đó số câu được ghi đúng giảm sau vòng sửa. Vòng v2 gắn lỗi với từng mã câu: chỉ sửa câu khi lỗi quy rõ cho AI soạn; trường hợp khác, kể cả chưa rõ nguyên nhân, chuyển cho AI giải thử lại mà không kết luận AI giải gây lỗi. Ứng viên hỏng không thay câu/đáp án gốc hợp lệ; tối đa một lượt sửa nội dung.

**Mẫu S + tần suất + V + O (đã có trong luồng):** `Bộ điều phối | với mỗi mã câu có lỗi cần xử lý | chọn | sửa câu hoặc giải thử lại.`

**Ví dụ:** Nếu AI soạn tạo hai lựa chọn cùng giá trị, sửa câu rồi cho AI giải thử câu mới; nếu lỗi không được quy rõ cho khâu soạn, chuyển AI giải thử giải lại trên câu hiện có. Nếu ứng viên mới không đạt kiểm, giữ câu/đáp án cũ và để cờ giáo viên xem.

**Bằng chứng / giới hạn:** Báo cáo N7 tại ASTRA commit `e1d7af2`, `docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md`, ghi 3 lượt mang nhãn `101/202/303`, mỗi cấu hình gồm 3 × 22 câu cùng nhóm nguyên hàm/tích phân. Đây là nhãn lượt, không khẳng định các lượt độc lập thống kê. Các số đúng và thời gian dưới đây được báo cáo trong N7; cách chấm và biên nhận ngoài Git chưa được kiểm độc lập trong lần đối chiếu này.

| Cấu hình v2 | Đúng trước → sau (trên 66 câu) | Sai còn lại, không bị cờ | Câu đúng bị cờ | Giây/lượt 22 câu, trung bình 3 lượt trước → sau |
| --- | ---: | ---: | ---: | ---: |
| Tuần tự | 55 → 65 (98,5%) | 1 | 2 | 182,6 → 223,8 |
| Song song | 63 → 65 (98,5%) | 1 | 0 | 148,4 → 186,2 |

Mỗi cấu hình còn **một câu sai không bị cờ** trong mẫu này; vì vậy 65/66 không phải là mọi lỗi đều được phát hiện. N7 ghi nhận **0 câu thoái hóa trong sáu lượt v2** (ba nhãn × hai cấu hình); đây là quan sát của mẫu đã chạy, không phải bảo đảm chung. Thời gian là trung bình mỗi lượt 22 câu, gồm xử lý model và biên dịch PDF; không gồm thời gian chuẩn bị, chấm điểm hay sửa mã. Hai lượt mang nhãn 101 tiếp tục từ checkpoint, và thời gian N7 cộng phần thực thi đã tích lũy trước khi dừng.

Trong các lượt v1 lịch sử, N7 báo số câu đúng giảm 58→52/66 ở tuần tự và 54→46/66 ở song song. N7 cũng báo các lượt v2 đạt 65/66 sau sửa. Tuy nhiên hợp đồng, prompt và quy trình đã thay đổi nên đây không phải so sánh nhân quả ghép cặp chứng minh v2 tốt hơn v1. Đây là benchmark hẹp; nhãn, cách chấm và biên nhận chưa được kiểm độc lập, và kết quả không đại diện cho mọi môn.

**Thông điệp chốt:** N7 ghi nhận kết quả v2 tăng trên các lượt đã thử; thay đổi giữa v1 và v2 chưa được tách thành phép so sánh nhân quả.

