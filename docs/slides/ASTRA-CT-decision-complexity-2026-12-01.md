> Slide numbers below are from the 87-slide deck before the cleanup. The deck is now 95 slides (main talk 1-86, appendix 87-95) with 6 new Component 2 slides (35, 44, 45, 48, 49, 52), so find slides by title, not by these numbers.

| # | Quyết định | Slide | Điểm (1-5) | Lý do (<=15 words) |
|---|---|---|---|---|
| | **Toàn hệ thống** | | | |
| 1 | Scope: THPT (một số môn) và V-ACT, loại các môn khác | 9-11 | 1 | Tiêu chí đơn giản: format chuẩn, đủ tài liệu |
| 2 | Chia 5 components, nối thành workflow 5 bước; lặp split → patterns → abstract → steps | 13-16, 22-24 | 2 | Mỗi câu hỏi ứng một component; thứ tự tuyến tính |
| 3 | Formal specs: input xem là natural language, bỏ file format; output và key có schema | 4-8, 17-18 | 2 | Một quy tắc abstraction, kèm đánh đổi parsing |
| | **1a. Exam modeling** | | | |
| 4 | Exam model giữ structure, type, shared material, mistake sau mỗi option sai; bỏ trình bày | 17-18, 25-26 | 2 | Quy tắc lọc: giữ thứ đổi cách viết, chấm |
| 5 | 4 cấp Paper → Section → Group → Question; group không bị tách | 27 | 2 | Cây phân cấp quen thuộc, thêm một ràng buộc |
| 6 | Ba question type có cách viết và check riêng, chung checklist theo slot | 17, 28-29 | 3 | Type quyết định author, key, check; fail thì draft lại |
| 7 | Nhập đề bằng template, form hoặc chat | 17 | 1 | Một lựa chọn: hỗ trợ cả ba cách |
| | **1b. Input processing** | | | |
| 8 | Không dùng một LLM call; tách tìm trang, đọc file, giữ structure, phân vai | 17, 30-32 | 2 | Một phương án bị loại, bốn kiểu lỗi |
| 9 | Phân vai file theo teacher's label và visible cues; sample chỉ lấy form | 33, 36-38 | 2 | Quy tắc đơn giản; đuôi file không đủ |
| 10 | Four containers: Requirements, Style examples, Knowledge excerpts, Findings | 36, 38 | 3 | Bốn đầu ra, mỗi loại có quy tắc sử dụng |
| 11 | Reader: rẻ nhất đủ tin cậy, xét từng trang (text → image → AI) | 34-35, 37, 39 | 3 | Bậc thang theo trang; cân chi phí và độ tin cậy |
| 12 | Quy trình Inventory → Role → Reader → Extract → Check → Hand off; flag conflict, teacher confirm matrix, không bịa | 35, 37-39 | 4 | Sáu bước phụ thuộc, nhiều trạng thái flag, cần ví dụ |
| | **2. Retrieval, planning, diversity** | | | |
| 13 | Một row cho mỗi câu (type, topic, level, points, sources); Plan → Retrieve → Vary → Composer | 40, 43-44 | 3 | Bốn bước phụ thuộc quanh cùng một row |
| 14 | Cắt nguồn theo natural boundaries, không fixed-size chunking | 19, 43 | 2 | Một quy tắc; ví dụ mất điều kiện put back |
| 15 | Topic pack (rule, example, mistake), không one-prompt hay flat search | 41-43, 45 | 3 | Hai phương án bị loại; pack gồm ba phần |
| 16 | Tách diversity thành A. mutation (chọn cách kể) và B. augmentation (nguồn cung); không nạp thêm samples | 46-47 | 3 | Hai bài toán phụ thuộc, xuất phát từ lỗi copy |
| 17 | Brief = reasoning × setting × rule; topic, level khóa; đổi số không tính | 48-49 | 3 | Ba trục, phần khóa, tổ hợp phải hợp lệ |
| 18 | Picker: giữ row, ưu tiên tổ hợp ít dùng nhất, hòa thì saved seed | 50 | 4 | Có usage history, seed, trạng thái qua nhiều đề |
| 19 | Augmentation bằng named transformation (reverse, đổi setting): AI draft → check → pool | 51-52 | 3 | Chuỗi năm khâu, tách viết khỏi duyệt |
| 20 | Năm checks trước khi giữ candidate; bị loại thì quay lại propose | 53-54 | 4 | Vòng lặp, năm điều kiện khác loại, người duyệt |
| | **3. Generation và verification** | | | |
| 21 | Tách planner (hỏi gì) khỏi generation/verification (viết, kiểm); worker module độc lập; telemetry không dùng để viết đề | 21, 56-57 | 2 | Ranh giới trách nhiệm đơn giản |
| 22 | Evaluation ladder 4 tiers, 7 checks; format/PDF là hard gate, speed/cost xét cuối | 58, 78 | 3 | Nhiều tiêu chí có thứ tự ưu tiên, ngưỡng |
| 23 | Không one-call; bốn roles Composer, Illustrator, Blind Solver, Reviewer theo kiểu exam committee | 20, 59-65, 68-69 | 3 | Bốn vai phụ thuộc, input và output riêng |
| 24 | Information isolation: mỗi role chỉ thấy phần được phép; Solver không thấy key; vẽ figure trước khi solve | 62-66, 69 | 3 | Quyền xem khác nhau; ảnh hưởng thứ tự chạy |
| 25 | Check-and-repair: Solver so key; Reviewer tìm bên sai, sửa một lần, solve lại, teacher review; bỏ Loop v1 (solve lại mù), v2 exact math check, khóa câu sạch | 65, 67, 74-77 | 5 | Vòng lặp, hai nhánh lỗi, locked state, giới hạn, cần năm slide |
| 26 | Scheduling: Design 1 pipeline (một writer, chồng bước) và Design 2 mỗi section một lane, theo analogy CPU | 70-73 | 4 | Dependencies, hai lịch chạy, đánh đổi tốc độ và context; cần timeline |
| 27 | Chọn Haiku 5.5 + Parallel + Loop v2, không dùng Opus 5.5 | 77-78 | 3 | Cân bốn tiers: format, accuracy, false alarms, time/cost |
| | **4. Review và export** | | | |
| 28 | Teacher xem check results, sửa, approve; export student paper và answer key nhiều format | 5, 8, 16, 67 | 2 | Cổng người duyệt rõ ràng; ít chi tiết thiết kế |
| | **5. Workspace và chatbot** | | | |
| 29 | Exam và chat chung workspace; chatbot điều phối chức năng sẵn có, direct UI vẫn dùng được | 16, 79, 86 | 1 | Một lựa chọn, giải thích trong một câu |
| 30 | Instruction Library: tập action hữu hạn, dùng lại UI–Backend handlers, không để LLM tự mò UI | 80, 86 | 2 | Một lựa chọn; đánh đổi bảo trì catalog |
| 31 | Structured intent: goal + target + constraints → workflow → verified effect | 81, 85-86 | 3 | Nhiều thành phần; câu giống nhau, tác động khác nhau |
| 32 | Rút rule từ patterns P1-P5 của teacher workflows, không vá từng câu; test held-out riêng | 82, 86 | 3 | Năm tình huống, mỗi tình huống một rule |
| 33 | Hybrid routing: local khi rule đủ, còn lại LLM; ground, validate, execute, check receipt, dừng/hỏi | 83-86 | 5 | State, routing, vòng thực thi, clarify; cân accuracy, chi phí |

**Khó nhất với người nghe lần đầu:** #25 check-and-repair, #33 hybrid routing, #26 scheduling, #18 picker, #20 augmentation checks.
#25: đủ chỗ, có ví dụ (x²=9 ở 67; 0.30/0.25 ở 76); cần nối "repair once" (67) với v1/v2 (74-77). #26: slides 70-73 và timeline đủ chỗ; nên nói rõ Design 2 mất "later Composer sees earlier questions".
#33: thiếu nhất; 83 dồn 5 bước vào bảng, 84 chỉ cho kết quả; cần một request đi qua cả 5 bước, gồm nhánh clarify hoặc LLM fallback.
#18: chỉ slide 50, ví dụ cho kết quả; cần bảng usage nhỏ cho thấy least-used và seed quyết định thế nào.
#20: ví dụ r=3 (53) mới đi qua phép giải; chưa minh họa năm checks hay nhánh bị loại.
