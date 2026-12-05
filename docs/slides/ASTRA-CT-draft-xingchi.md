# ASTRA — Mạch thuyết trình Computational Thinking

Bản nháp của Xingchi, vai trò tác giả · 01/12/2026 · Tiếng Việt · 20 slide nội dung.

Tài liệu dành cho nhóm Trial and Success dựng bài trình bày cuối kỳ CSC10014. Đây là storyline và ghi chú người nói, chưa phải bộ slide đã dựng. Yêu cầu trong brief hiện tại được ưu tiên; kế hoạch CT ngày 12/11 được dùng làm nền, không coi những chỗ còn đề xuất của kế hoạch đó là tính năng đã hoàn tất.

**Luận điểm xuyên suốt:** ASTRA biến việc “nhờ AI viết đề” thành một quy trình có đầu vào rõ, trách nhiệm tách biệt, phép kiểm cụ thể và quyền duyệt của giáo viên. Bốn trụ Computational Thinking (CT, tư duy tính toán) xuất hiện nhiều lần trong các quyết định ấy.

**Nhịp kể:** xác định bài toán → chia việc → chuẩn hóa đầu vào → bảo đảm đa dạng → chọn mô hình và kiến trúc → sửa có mục tiêu → đưa quy trình vào hội thoại → đánh giá và nhìn lại giới hạn. Có thể dành khoảng 18–22 phút; đây là đề xuất biên tập vì brief không quy định thời lượng.

## Cách dùng bản nháp

- Dòng tiêu đề của mỗi mục “Slide” là **tiêu đề chiếu chính xác**, có thể chép nguyên văn. Chỉ đưa câu chốt, ví dụ hoặc hình chính lên slide; các trường còn lại dành cho ghi chú người nói.
- Các câu mẫu được tách bằng `|` theo **S (chủ ngữ) + tần suất/điều kiện lặp + V (động từ) + O (bổ ngữ)**. Khi nói, bỏ dấu `|`. “Mỗi” và “luôn” chỉ dùng cho quy tắc trong phạm vi nêu rõ, không diễn đạt xác suất AI trả lời đúng. Nhận định về thói quen giáo viên được ghi là giả thuyết thiết kế, chưa phải kết quả khảo sát.
- **Có mã nguồn:** hành vi đã được lần theo ở mốc Git được dẫn; chưa đồng nghĩa chạy thật thành công. **Kiểm mô phỏng:** chạy bằng dữ liệu/phản hồi định sẵn. **Số liệu báo cáo:** kết quả nhóm đã ghi trong repo, tác giả bản nháp chưa chạy lại hoặc mở biên nhận gốc trên Windows. **Đề xuất:** hướng thiết kế chưa có bằng chứng nghiệm thu trong nguồn đã đọc.
- Phân biệt **MAS lập kế hoạch**, bộ nhận đầu vào và trả kế hoạch theo ô, với **luồng đa tác nhân sinh đề**, gồm Composer, Illustrator, Solver và Reviewer. Cùng tên MAS không làm hai thành phần này trở thành một đường chạy.
- Ví dụ đạo hàm xuyên suốt là **ví dụ tự tạo để giải thích**, không phải câu của một lượt sinh đề đã quan sát. Bộ benchmark được trích lại dùng nguyên hàm/tích phân có kiểm soát.

## Mốc nguồn và cách kiểm lại

Mã nguồn lõi của bản kiểm kê workflow được ghim tại `dda66661fcc8cde37c85e7d55d8857ecb8cc9764`; thay đổi giao diện sau đó được đọc tại `1ace6422011fb180e98e4a00bcae2c4d5f4b08a3`. Lịch sử và tài liệu ASTRA trong bản nháp được đọc từ các Git object này, không suy từ working tree cũ đang ở `1035b9e`. Không fetch hoặc kiểm GitHub trong nhiệm vụ này; trạng thái PR dưới đây là **ảnh chụp bằng chứng ngày 30/11/2026**, không khẳng định trạng thái hiện tại ngày 01/12.

| Mã | Nguồn | Dùng để chứng minh điều gì |
| --- | --- | --- |
| N1 | `/Users/huynguyen/Lecturing_Source/AGENTS.md`, nhất là directive 27–31 | Kỷ luật ghi rõ phạm vi, giải thích thuật ngữ và không dùng trạng thái kỹ thuật làm chứng nhận nội dung. Quy tắc sản phẩm Lecturing không tự trở thành quy tắc ASTRA. |
| N2 | `/Users/huynguyen/Documents/ASTRA/tmp/astra-workflow-delivery-2026-11-30-reviewed/docs/slides/astra-workflow-inventory.md` | Luồng THPT Toán thực tế; dữ liệu từng vai trò thấy; sửa theo câu; phân biệt main và nhánh tích hợp. |
| N3 | Cùng thư mục N2: `astra-workflow-cold-read.md` | Các hiểu nhầm đã được người đọc độc lập phát hiện và làm rõ; chỉ đánh giá khả năng hiểu và khớp nguồn. |
| N4 | Cùng thư mục N2: `astra-workflow-delivery-notes.md` và `astra-workflow-check-receipt.json` | Mốc Git; 21 kiểm thử mô phỏng; smoke MAS 34 ô, ready kèm 66 cảnh báo; các phần chưa chạy thật. |
| N5 | `ASTRA@1ace642:docs/ct-slide-plan.en.md`, `docs/ct-slide-plan.md`, `docs/MVP_SPEC.md`, đoạn “Diversity” | Mạch CT và góp ý ngày 12/11; đa dạng vẫn là bài toán mở trong đặc tả MVP tại mốc đọc. |
| N6 | `ASTRA@1ace642:docs/mas/ASTRA_MAS_INGEST_FLOW.md`; `docs/mas/ASTRA_MAS_IO_CONTRACT.md` | Hợp đồng và luồng được tài liệu hóa của MAS lập kế hoạch; trạng thái ready/blocked và các giới hạn. Lõi biên dịch không được audit từng dòng. |
| N7 | `ASTRA@1ace642:docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md` §§2–5; lịch sử `e1d7af2` | Báo cáo ba seed ngày 29/11, runtime đánh giá `3cd28cd`; phân biệt loop cũ và sửa có mục tiêu. |
| N8 | `ASTRA@1ace642:docs/reports/RAG_BENCHMARK_REPORT.md` §§1.3, 3, 5–6; lịch sử `83c2263` | Lựa chọn model trong thí nghiệm; truy xuất theo gói chủ đề; kết quả và thất bại của phép so sánh có/không RAG. |
| N9 | `ASTRA@1ace642:docs/agent-main-v2/SEMANTIC_WORKFLOWS.md`, `LIVE_CHAT_RESULTS.md`; đối chiếu bảng context ở N2 | Kiến trúc diễn giải hội thoại, thực thi qua công cụ và giới hạn đánh giá. Từng checkpoint có mốc riêng; không suy trạng thái triển khai mới từ checkpoint cũ. |
| N10 | Git ASTRA: `b6f0f77` ngày 27/11, `6cf1255` ngày 27/11, `635d98f` ngày 29/11, `1984553`, `dda6666`, `1ace642` | Dấu vết thay đổi về nhận tài liệu, tài liệu hóa intake, sửa đúng câu, chồng lấp công việc và cập nhật preview. Lịch sử có thay đổi không tự chứng minh chất lượng. |

Với nguồn nằm trong Git nhưng chưa có trong working tree hiện tại, đọc bằng mẫu lệnh: `git -C /Users/huynguyen/Documents/ASTRA show 1ace642:docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md`.

---

## Slide 01 — ASTRA biến yêu cầu thành đề kiểm được

**Mục đích:** Định nghĩa thành công bằng một gói đề giáo viên có thể xem xét, thay vì bằng việc AI trả một đoạn văn.

**Trụ CT:** Xác định bài toán; mở đường cho trừu tượng hóa đầu vào và đầu ra.

**Quyết định kể:** Đầu vào gồm ý định, định dạng và tài liệu tùy chọn. Đầu ra gồm đề học sinh, khóa/lời giải riêng và các điểm cần xem lại. Chất lượng cần xét đồng thời nội dung, cấu trúc và khả năng sử dụng.

**Câu mẫu S + tần suất + V + O:**
- `Giáo viên | trong mỗi lượt soạn | cung cấp | mục tiêu của đề.` — mô hình công việc giả định.
- `ASTRA | trước mỗi lần xuất ở luồng UI được mô tả | kiểm tra | phê duyệt của phiên bản hiện tại.` — quy tắc có mã nguồn.

**Thông điệp chốt:** Một đề kiểm được cần cả nội dung, ràng buộc và dấu vết kiểm tra.

**Ví dụ cụ thể:** “Soạn đề Toán lớp 12 theo khung THPT, tập trung đạo hàm.” Gói trả về cần cho phép giáo viên thấy đề nào, đáp án nào và câu nào còn bất đồng; câu chữ lưu loát chưa trả lời được các câu hỏi ấy.

**Hình và nhịp chuyển:** Một sơ đồ đầu vào → quy trình → gói đề; tách tệp học sinh và dữ liệu riêng của giáo viên. Chuyển bằng câu: “Muốn kiểm được, nhóm phải biến yêu cầu này thành những quyết định nào?”

**Bằng chứng / đánh giá:** N2, các mục system flow và approval/export; N5, phần định nghĩa bài toán. Đánh giá cuối cùng cần có nhãn nội dung độc lập, không chỉ trạng thái hoàn tất.

**Giới hạn:** Các sơ đồ chi tiết tiếp theo lấy THPT Toán không-demo làm đường chính; không mặc định đúng cho mọi môn và định dạng.

## Slide 02 — Bốn trụ CT dẫn tới quyết định thiết kế

**Mục đích:** Giúp người nghe nhận ra CT trong các quyết định sắp kể.

**Trụ CT:** Phân rã; nhận diện mẫu; trừu tượng hóa; thiết kế thuật toán.

**Quyết định kể:** Gắn từng trụ với một câu hỏi: chia việc gì; phần nào lặp lại; giữ mô hình dữ liệu nào; thực hiện và dừng theo bước nào. Các trụ quay lại ở nhiều tầng của hệ thống.

**Câu mẫu S + tần suất + V + O:**
- `Nhóm | ở mỗi tầng thiết kế | chia | bài toán thành các việc có thể kiểm riêng.`
- `Nhóm | khi nhiều trường hợp có chung ràng buộc | giữ | một mô hình chung.`

Hai câu trên là cách tổ chức lập luận của bài nói, không phải số liệu khảo sát quá trình nhóm làm việc.

**Thông điệp chốt:** CT có ích khi tạo ra một quyết định có thể giải thích và kiểm tra.

**Ví dụ cụ thể:** Phân rã tạo các vai trò soạn–vẽ–giải–review; nhận diện mẫu cho thấy nhiều câu cùng dạng có cấu trúc chung; trừu tượng hóa tạo slot; thuật toán quy định đường sửa và điều kiện dừng.

**Hình và nhịp chuyển:** Bốn biểu tượng gắn với bốn câu hỏi, cùng trỏ vào ví dụ một câu Toán. Chuyển sang việc phân rã bài toán đầu tiên.

**Bằng chứng / đánh giá:** N5 cung cấp khung bốn trụ. N2 cung cấp các thành phần cụ thể để ánh xạ. Người nghe phải lần được từ mỗi nhãn CT đến một cấu trúc hay bước xử lý.

**Giới hạn:** Đây là ánh xạ phân tích của tác giả. Không đưa các nhãn loại suy luận hoặc kỹ thuật chưa đối chiếu bài giảng vào như kết luận của giảng viên.

## Slide 03 — Chia bài toán thành ba phần phụ thuộc

**Mục đích:** Giải thích vì sao chỉ cải thiện prompt chưa giải được toàn bộ việc soạn đề.

**Trụ CT:** Phân rã theo chức năng, có chỉ rõ quan hệ phụ thuộc.

**Quyết định kể:** Tách thành hiểu đầu vào, tạo nội dung theo mô hình đề và kiểm đầu ra. Đầu vào quyết định cái cần sinh; mô hình đề quyết định cái cần kiểm; lỗi quan sát được quay lại điều chỉnh thiết kế.

**Câu mẫu S + tần suất + V + O:**
- `Bộ lập kế hoạch | với mỗi yêu cầu đủ điều kiện | xác định | ràng buộc cho các câu.`
- `Bộ kiểm tra | sau mỗi bản nháp | đối chiếu | nội dung với ràng buộc đã xác lập.`

Đây là mô hình trách nhiệm; đường nối cụ thể của MAS vào UI vẫn cần phân biệt theo nhánh.

**Thông điệp chốt:** Mỗi phần có trách nhiệm riêng, nhưng dùng chung dữ liệu đã kiểm.

**Ví dụ cụ thể:** Đủ 22 câu chưa chứng minh đúng chủ đề; đúng chủ đề chưa chứng minh đáp án đúng. Ba việc này cần những phép kiểm khác nhau.

**Hình và nhịp chuyển:** Cây ba nhánh, thêm hai mũi tên phụ thuộc và một mũi tên phản hồi. Chuyển: “Điểm bắt đầu là làm rõ chúng ta thực sự đã đọc được gì.”

**Bằng chứng / đánh giá:** N5, phần ba bài toán con; N2, planner, validator và agent inventory. Có thể kiểm từng cửa bằng lỗi đầu vào, thiếu bằng chứng và bất đồng đáp án.

**Giới hạn:** Một sơ đồ trách nhiệm không chứng minh cả ba phần đã được nối trên cùng một đường chạy giao diện.

## Slide 04 — Tách các bước đọc và hiểu đầu vào

**Mục đích:** Giải thích quyết định xử lý đầu vào nhiều bước bằng nhu cầu phát hiện mất mát và giới hạn phạm vi.

**Trụ CT:** Phân rã và thiết kế thuật toán.

**Quyết định kể:** Theo hợp đồng MAS lập kế hoạch: kiểm giới hạn/kiểm kê tệp → đọc theo loại tệp → ghi phần thiếu → xác định phạm vi → điền các ô được phép → kiểm kết quả. Mỗi bước trả dữ liệu có cấu trúc và các điểm chưa chắc chắn.

**Câu mẫu S + tần suất + V + O:**
- `Bộ đọc | với mỗi tệp được nhận | kiểm kê | loại tệp và giới hạn đầu vào.`
- `Bộ lập kế hoạch | sau mỗi bước đọc | giữ | bằng chứng và phần đọc thiếu.`

Các câu mô tả hành vi được tài liệu hóa của MAS, không mô tả một lượt UI đa phương thức đã nghiệm thu.

**Thông điệp chốt:** Đọc được một phần tài liệu không có nghĩa hiểu đủ yêu cầu của cả đề.

**Ví dụ cụ thể:** Một DOCX có bảng và công thức có thể mất nội dung khi chuyển đổi. Biên nhận cần nêu phần mất; chỉ phần đã xác lập mới có thể làm căn cứ lập kế hoạch.

**Hình và nhịp chuyển:** Dải năm bước; dấu cảnh báo đi cùng dữ liệu thay vì biến mất sau bước đọc. Chuyển: “Sau khi biết bằng chứng nào dùng được, ta giải quyết yêu cầu còn thiếu ra sao?”

**Bằng chứng / đánh giá:** N6, luồng A–C; N10, `6cf1255` và `b6f0f77`. N4 chỉ quan sát callback fixture của CSV, không quan sát đầy đủ PDF quét hoặc công thức DOCX.

**Giới hạn:** Lõi MAS được đóng gói dạng biên dịch; bản điều tra không audit từng recipe bên trong. Ở main đã kiểm, UI tải tài liệu thành văn bản tham khảo và chưa gọi `prepare_plan` của MAS.

## Slide 05 — Hỏi phần thiếu, giữ phần đã rõ

**Mục đích:** Giải thích lựa chọn intake có trạng thái và xác nhận bằng một tình huống giáo viên dễ hiểu.

**Trụ CT:** Nhận diện mẫu yêu cầu chưa đủ; trừu tượng hóa thành cấu hình; thuật toán làm rõ.

**Quyết định kể:** Giữ những thông tin đã có căn cứ, hỏi chỗ ảnh hưởng đến tác vụ và hiển thị cấu hình trước khi sinh. Tách hội thoại làm rõ khỏi bước tự động đọc/lập kế hoạch ở slide 04.

**Câu mẫu S + tần suất + V + O:**
- `Giáo viên | đôi khi | nêu | mục tiêu trước định dạng.` — giả thuyết thiết kế, chưa có thống kê người dùng.
- `Trợ lý | khi yêu cầu còn mơ hồ | hỏi | thông tin cần để chọn tác vụ.` — quy tắc của luồng diễn giải.

**Thông điệp chốt:** Hệ thống chỉ hoàn thiện phần chưa rõ khi còn giữ được nguồn của phần đã rõ.

**Ví dụ cụ thể:** “Tôi cần đề Toán 12 về đạo hàm” chưa đồng nghĩa người dùng đã chọn khung THPT 90 phút, 22 câu. Sau khi người dùng chọn khung đó, yêu cầu 45 phút cần được xử lý như một khác biệt về định dạng, không âm thầm đổi khung cố định.

**Hình và nhịp chuyển:** Ba lượt hội thoại tự tạo: mục tiêu → làm rõ định dạng → tóm tắt chờ xác nhận. Chuyển sang mô hình dữ liệu lưu cấu hình đó.

**Bằng chứng / đánh giá:** N2, teacher workspace, contracts và fixed-frame limitations; N9, phân biệt chuẩn bị cấu hình với yêu cầu sinh đề. Nhánh #89/#90 trong ảnh chụp 30/11 có thêm cửa xác nhận intake; chưa phải main của mốc lõi.

**Giới hạn:** Không diễn đạt thành “trợ lý đã hiểu mọi cách nói”. Bộ kiểm với ý định gán sẵn chưa đo được khả năng hiểu ngôn ngữ của model.

## Slide 06 — Mỗi câu có địa chỉ và ràng buộc

**Mục đích:** Cho thấy phép trừu tượng hóa giúp kiểm cấu trúc và sửa đúng vị trí.

**Trụ CT:** Trừu tượng hóa; nhận diện mẫu cấu trúc câu.

**Quyết định kể:** Slot là một câu có ID; cell là ô kế hoạch ở mức câu hoặc ý. Mỗi ô gắn địa chỉ, chủ đề, yêu cầu và mức độ. Giữ riêng “tệp ma trận tải lên”, “truy vấn truy xuất” và trường `matrix` mà Reviewer nhận, tức Request nội bộ được tuần tự hóa.

**Câu mẫu S + tần suất + V + O:**
- `Một câu P2 trong khung Toán đang xét | luôn | chứa | bốn ý a–d.`
- `Bộ ánh xạ | với mỗi ô kế hoạch | giữ | địa chỉ phần, câu và ý.` — quy tắc của adapter ở nhánh tích hợp.

**Thông điệp chốt:** Địa chỉ làm cho yêu cầu và lỗi trở nên cụ thể.

**Ví dụ cụ thể:** 12 câu P1 + 4 câu P2 + 6 câu P3 = 22 slot; 12 + 4 × 4 + 6 = 34 cell. “P2, câu 1, ý b” rõ hơn “một câu đúng/sai có vấn đề”.

**Hình và nhịp chuyển:** Phóng to một slot P2 thành bốn cell, kèm phép tính 34 → 22. Chuyển: “Có địa chỉ rồi, mỗi câu cần nguồn nào?”

**Bằng chứng / đánh giá:** N2, thuật ngữ và MAS mapping; N3 xác nhận đây từng là điểm dễ hiểu nhầm. Smoke N4 trả 34 ô, trạng thái ready và 66 cảnh báo không chặn: 33 chủ đề được tổng hợp, 33 mục tiêu mặc định chưa được duyệt.

**Giới hạn:** Ready nghĩa là ứng viên đạt điều kiện của hợp đồng, không phải không còn cảnh báo hay được giáo viên duyệt. Adapter MAS-to-slot ở #88 vẫn là nhánh riêng trong mốc nguồn.

## Slide 07 — Chọn nguồn theo câu đang cần soạn

**Mục đích:** Giải thích lựa chọn dữ liệu có cấu trúc và context có phạm vi.

**Trụ CT:** Nhận diện mẫu kiến thức/dạng bài; trừu tượng hóa bằng gói chủ đề; thuật toán truy xuất.

**Quyết định kể:** RAG, tức lấy tài liệu liên quan để bổ sung ngữ cảnh cho model, truy xuất bằng ràng buộc của slot. Composer nhận nguồn của phần và các câu đang soạn. Ở đường Toán main, thiếu bằng chứng bắt buộc làm dừng trước khi soạn.

**Câu mẫu S + tần suất + V + O:**
- `Bộ truy xuất | với mỗi slot bắt buộc | tìm | bằng chứng khớp yêu cầu.`
- `Composer | trong mỗi lượt soạn một phần | nhận | nguồn đã lọc cho phần đó.`

**Thông điệp chốt:** Nguồn hữu ích phải khớp nhiệm vụ và còn truy được xuất xứ.

**Ví dụ cụ thể:** Slot tính đạo hàm cần kiến thức, dạng bài và lỗi hay gặp liên quan đạo hàm; tài liệu của một chủ đề khác không làm slot đó đầy đủ hơn.

**Hình và nhịp chuyển:** Một slot → một gói bằng chứng → Composer; có nhánh “thiếu nguồn” dừng trước Composer. Chuyển sang câu hỏi: “Dùng chung nguồn có làm các đề giống nhau?”

**Bằng chứng / đánh giá:** N2, RAG binder và Composer context. N8 báo cáo trên 40 trường hợp ma trận: độ chính xác theo chương trình từ 0,457 với truy xuất phẳng lên 0,9032 với gói chủ đề có cấu trúc. Đây là điểm truy xuất, không phải độ đúng đáp án.

**Giới hạn:** Bộ truy xuất còn có ca ngoài phạm vi lọt qua trong báo cáo. Quy tắc đủ ID và đủ văn bản không chứng minh nguồn thực sự đúng về nội dung; các môn khác không mặc định chạy Math RAG.

## Slide 08 — Đổi số chưa tạo ra một dạng bài mới

**Mục đích:** Định nghĩa đa dạng trước khi chọn cách tạo thêm câu.

**Trụ CT:** Nhận diện mẫu; phân rã tiêu chí đa dạng.

**Quyết định kể:** Phân biệt thay câu chữ, thay tham số và thay cách suy luận. “Họ câu hỏi” trong phần đề xuất là nhóm dùng cùng phép suy luận chính. Đo thêm số họ độc lập, không chỉ đếm tổng câu hoặc độ khác nhau của văn bản.

**Câu mẫu S + tần suất + V + O:**
- `Các câu cùng họ | dù đổi hệ số nhiều lần | giữ | phép suy luận chính.` — định nghĩa thao tác cho phương án đánh giá.
- `Giáo viên | khi dùng lại một ma trận | có thể cần | các dạng suy luận khác nhau.` — nhu cầu giả định, chưa có khảo sát tần suất.

**Thông điệp chốt:** Đa dạng văn bản và đa dạng tư duy cần được đo riêng.

**Ví dụ cụ thể:** Tính đạo hàm của x² và 3x² vẫn dùng cùng quy tắc. Suy ra khoảng đồng biến từ dấu đạo hàm đòi hỏi một nhiệm vụ khác, dù cùng thuộc chủ đề đạo hàm.

**Hình và nhịp chuyển:** Ba câu tự tạo: hai câu chung một họ, một câu khác dạng. Chuyển: “Ta dùng hai cách bổ sung nhau: biến đổi theo luật và đề xuất bằng LLM.”

**Bằng chứng / đánh giá:** N5, slide đa dạng và đoạn diversity ở MVP_SPEC, vẫn liệt kê các hướng thử. N8 có chỉ số khác nhau của câu chữ; chỉ số đó không trực tiếp đếm họ suy luận.

**Giới hạn:** Chưa có số đo đa dạng theo họ hoặc bằng chứng một hệ mutation hoàn chỉnh trong những nguồn đã đọc. Đây là phần thiết kế cần đánh giá, không phải thành quả đã nghiệm thu.

## Slide 09 — Biến đổi tham số bằng luật kiểm được

**Mục đích:** Trình bày mutation như một cách tạo biến thể có miền áp dụng rõ.

**Trụ CT:** Trừu tượng hóa thành họ tham số; thiết kế thuật toán sinh và kiểm.

**Quyết định kể — đề xuất:** Mutation là phép biến đổi có luật trên một họ câu hỏi. Xác định tham số được đổi, miền giá trị, cách tính lại khóa và các điều kiện phải giữ. Chỉ giữ biến thể vượt qua phép kiểm.

**Câu mẫu S + tần suất + V + O:**
- `Bộ sinh biến thể | với mỗi giá trị a hợp lệ | tính lại | đáp án và phương án nhiễu.`
- `Bộ kiểm | trước mỗi lần giữ biến thể | loại | phương án trùng và trường hợp suy biến.`

Hai câu mô tả thuật toán được đề xuất, chưa phải chức năng ASTRA đã quan sát.

**Thông điệp chốt:** Một phép đổi số chỉ đáng dùng khi ta giữ được tính hợp lệ của cả câu.

**Ví dụ cụ thể:** Họ tự tạo f(x) = ax², a thuộc {1, 2, 3, 4, 5}; hỏi f′(2). Khóa là 4a; nhiễu có thể là a, 2a, 8a. Vì a khác 0, bốn giá trị phân biệt. Với a = 2, khóa là 8; a = 3, khóa là 12.

**Hình và nhịp chuyển:** Một cây tham số nhỏ đi qua cửa kiểm rồi tạo hai biến thể. Chuyển: “Luật này tạo thêm số lượng, nhưng chưa tự tạo thêm họ suy luận.”

**Bằng chứng / đánh giá:** N5 có hướng code gán tham số và đề xuất đổi số bằng luật. Cần đo tỷ lệ biến thể hợp lệ, khóa đúng, nhiễu phân biệt và độ phủ miền tham số bằng phép kiểm độc lập.

**Giới hạn:** Không tự động đổi số trong trích dẫn hoặc dữ liệu có nguồn thật. Ví dụ này không chứng minh luật tổng quát cho mọi bài toán; mỗi họ mới cần điều kiện và phép kiểm riêng.

## Slide 10 — Dùng LLM để đề xuất dạng câu mới

**Mục đích:** Nêu vai trò bổ sung của LLM augmentation và cách ngăn nó làm lệch kế hoạch.

**Trụ CT:** Nhận diện mẫu ở mức dạng bài; phân rã sinh–kiểm; thuật toán chọn ứng viên.

**Quyết định kể — đề xuất:** LLM augmentation là dùng model đề xuất câu hoặc họ mới từ nguồn và mục tiêu được phép. Gói đề xuất cần lưu nguồn, quan hệ với câu gốc và trục đã thay đổi; sau đó kiểm phạm vi, giải độc lập và kiểm gần trùng.

**Câu mẫu S + tần suất + V + O:**
- `LLM | ở mỗi lượt mở rộng được cho phép | đề xuất | một cách hỏi khác.`
- `Bộ kiểm | trước mỗi lần nhận ứng viên | đối chiếu | mục tiêu của slot và lời giải độc lập.`

**Thông điệp chốt:** LLM mở rộng không gian ứng viên; phép kiểm quyết định ứng viên nào được giữ.

**Ví dụ cụ thể:** Từ họ f(x) = ax², model đề xuất câu viết tiếp tuyến tại x = 1, có kết quả y = 2ax − a. Câu này chỉ dùng được trong slot cho phép mục tiêu viết tiếp tuyến; không được thay vào slot chỉ yêu cầu tính giá trị đạo hàm.

**Hình và nhịp chuyển:** Hai nhánh mutation và LLM augmentation gặp nhau tại cửa kiểm chung. Chuyển: “Model nào đủ làm từng nhiệm vụ, và ta chọn bằng bằng chứng gì?”

**Bằng chứng / đánh giá:** Yêu cầu nghiên cứu đến từ brief; N5 xác nhận đa dạng còn mở. Đề xuất so sánh ba nhánh trên cùng kế hoạch: mutation, augmentation, kết hợp; báo số họ hợp lệ, tỷ lệ gần trùng, lỗi nội dung, token và thời gian, kể cả ứng viên bị loại.

**Giới hạn:** Chưa có kết quả đối chứng cho ba nhánh. Hai model đồng ý không đủ làm chuẩn đúng; giữ nguồn gốc không đồng nghĩa có quyền sử dụng nguồn.

## Slide 11 — Chọn mô hình theo phép kiểm nhiệm vụ

**Mục đích:** Giải thích lựa chọn model như một đánh đổi được đo, tránh lấy nhãn model làm kết luận.

**Trụ CT:** Phân rã theo vai trò; thuật toán thử–đo–chọn.

**Quyết định kể:** Mô tả lựa chọn thực sự trong benchmark: provider có thể cấu hình, đầu ra theo schema, phép kiểm số học bằng code và model được thử trên nhiệm vụ cụ thể. Phân biệt model làm benchmark học thuật với model diễn giải hội thoại.

**Câu mẫu S + tần suất + V + O:**
- `Nhóm đánh giá | trước mỗi lựa chọn trong thí nghiệm | kiểm | khả năng vượt qua hợp đồng của nhiệm vụ.`
- `Bộ đo | với mỗi lần gọi được ghi nhận | lưu | nhãn model, token và thời gian.`

**Thông điệp chốt:** Chọn một model cho một phép đo không chứng minh nó tốt nhất cho toàn hệ thống.

**Ví dụ cụ thể:** N8 ghi model mang nhãn proxy `nghi/claude-haiku-4.5` vấp hợp đồng P3; thăm dò `nghi/claude-sonnet-4.6` vẫn vấp hai lỗi cấu trúc. Nhóm dùng `nghi/claude-haiku-5.5` cho E-R4 sau tiền kiểm Composer trên hai bộ đề.

**Hình và nhịp chuyển:** Ma trận nhỏ “nhiệm vụ / hợp đồng đạt / tài nguyên / giới hạn”, không xếp hạng thương hiệu. Chuyển: “Cùng một model cũng cần tách trách nhiệm và context.”

**Bằng chứng / đánh giá:** N8 §1.3; N7 ghi rõ nhãn model của benchmark. Các chuỗi trên là nhãn được proxy/báo cáo ghi, chưa được tác giả xác minh độc lập định danh model upstream. Chi phí quy đổi theo bảng giá tham chiếu, không phải hóa đơn proxy.

**Giới hạn:** Phép thử hai lỗi của Sonnet không so sánh tổng thể năng lực toán. Không có đối chứng local-vs-cloud hoặc fine-tuning đủ để kết luận ưu thế; cũng chưa có quyết định được ghi trong `docs/DECISIONS.md`, vốn còn trống ở mốc đọc.

## Slide 12 — Tách người soạn khỏi người giải

**Mục đích:** Giải thích thiết kế đa tác nhân bằng trách nhiệm và ranh giới thông tin.

**Trụ CT:** Phân rã; trừu tượng hóa giao tiếp giữa vai trò.

**Quyết định kể:** Composer soạn câu; Illustrator tạo mã hình; Solver giải từ nội dung học sinh; Reviewer đối chiếu câu, lời giải và ràng buộc. Orchestrator là code điều phối, kiểm dữ liệu và giới hạn, không cần một model riêng chỉ để giao việc.

**Câu mẫu S + tần suất + V + O:**
- `Solver | trong mỗi lượt giải ban đầu của đường Toán này | nhận | đề học sinh và mã hình.`
- `Code điều phối | ở mỗi cửa giao dữ liệu | kiểm tra | hợp đồng đầu vào và đầu ra.`

**Thông điệp chốt:** Tách vai trò có ý nghĩa khi tách cả việc được giao và dữ liệu được xem.

**Ví dụ cụ thể:** Composer có khóa A của câu đạo hàm. Gói Solver chỉ có ID, đề bài, lựa chọn, văn bản các ý và hình; không có trường answer, solution hoặc calculation riêng của Composer.

**Hình và nhịp chuyển:** Bốn vai trò; vẽ dấu chặn giữa khóa riêng của Composer và Solver. Chuyển: “Các việc này phụ thuộc nhau ra sao trong thời gian?”

**Bằng chứng / đánh giá:** N2, agent inventory và blind Solver boundary; N4 ghi 21 test qua trên ba tệp, gồm test dùng giá trị đánh dấu để bắt rò khóa. Đây là kết quả đã được người làm workflow ghi lại, không phải lượt test mới của bản nháp.

**Giới hạn:** Không gửi trường đáp án chưa chứng minh câu chữ hoặc hình không hé đáp án. Các vai trò dùng cùng họ model vẫn có thể chia sẻ thiên lệch; Reviewer nhận source, không nhận ảnh PDF đã render.

## Slide 13 — Chạy theo quan hệ phụ thuộc của việc

**Mục đích:** Giải thích lựa chọn kiến trúc tuần tự hay song song từ cấu trúc tác vụ.

**Trụ CT:** Phân rã theo phần; thiết kế thuật toán bằng đồ thị phụ thuộc.

**Quyết định kể:** Mỗi phần có Composer → Illustrator nếu cần → Solver. Khi một phần sẵn sàng, Solver của phần đó có thể chạy; chỉ bước ghép và Reviewer toàn đề cần chờ các phần. Concurrency là số lượt Composer được chạy đồng thời, được cấu hình theo giới hạn tài nguyên.

**Câu mẫu S + tần suất + V + O:**
- `Solver của một phần | khi phần đó sẵn sàng | xử lý | các câu của phần ấy.`
- `Reviewer | ở mỗi lượt review toàn đề | kiểm tra | bản đề được ghép.`

**Thông điệp chốt:** Song song hóa từ quan hệ phụ thuộc giúp giảm thời gian chờ có thể tránh được.

**Ví dụ cụ thể:** P2 hoàn thành trước P1 thì Solver P2 có thể bắt đầu trong lúc P1 còn soạn. Không vẽ Reviewer toàn đề chạy trước khi có đủ các phần.

**Hình và nhịp chuyển:** Ba làn P1/P2/P3 có đoạn chồng lấp rồi hội tụ. Chuyển: “Nếu phát hiện lỗi, ta quay về đâu trên đồ thị?”

**Bằng chứng / đánh giá:** N2, main streamed Math; N7 §1 và ví dụ seed 303; lịch sử `1984553`. Benchmark có cấu hình concurrency 3; mốc main trong inventory có mặc định 1, cho phép 1–3.

**Giới hạn:** Không nói main luôn chạy ba Composer. Mức song song có thể chịu quota; tổng latency của từng call khác thời gian chờ thực tế của cả lượt. Không trộn đồ thị này với generic pipeline-v3.

## Slide 14 — Sửa đúng câu và đúng tác nhân

**Mục đích:** Làm rõ quyết định targeted repair, tức sửa có mục tiêu theo ID và nguồn lỗi.

**Trụ CT:** Phân rã lỗi; thuật toán rẽ nhánh có giới hạn.

**Quyết định kể:** Với từng ID có lỗi hành động được: nếu lỗi quy rõ cho Composer thì sửa câu, vẽ lại nếu cần và giải độc lập lại; nếu chỉ quy cho Solver thì giữ câu và giải lại. Nếu một câu có cả hai loại, nhánh Composer được ưu tiên. Các câu không thuộc danh sách sửa được giữ.

**Câu mẫu S + tần suất + V + O:**
- `Bộ sửa | với mỗi ID được gắn lỗi cụ thể | chọn | nhánh Composer hoặc Solver.`
- `Solver | sau mỗi câu được Composer thay thế | giải lại | nội dung học sinh của câu đó.`

**Thông điệp chốt:** Vòng sửa cần biết sửa cái gì, do ai sai và khi nào dừng.

**Ví dụ cụ thể:** Hai phương án cùng bằng 22 là lỗi ở câu hỏi, cần sửa Composer. Nếu chỉ lời giải Solver tính sai trên một câu còn nguyên, chỉ giải lại. Ví dụ tự tạo này minh họa cách quy trách nhiệm, không phải log của một lượt chạy.

**Hình và nhịp chuyển:** Một cây quyết định cho **một câu bị cờ**; các nhánh hội tụ về báo cáo kết hợp. Chuyển sang số đo trước/sau sửa.

**Bằng chứng / đánh giá:** N2, `thpt/repairs.py` và orchestrator; N3 xác nhận sơ đồ phải theo từng câu; lịch sử `635d98f`. Một lượt sửa nội dung; Reviewer chỉ gọi một lần. Lỗi schema và retry transport là các cơ chế khác.

**Giới hạn:** Không có Reviewer vòng hai chứng nhận bản sửa. Ứng viên sửa không đạt điều kiện không thay bản gốc hợp lệ; vẫn cần giữ cờ và bằng chứng cho giáo viên, không tự coi là đã giải quyết xong.

## Slide 15 — Đo tác dụng của một lượt sửa

**Mục đích:** Đưa bằng chứng vào ngay sau quyết định kiến trúc, kèm phạm vi đủ để diễn giải.

**Trụ CT:** Thiết kế thuật toán và đánh giá vòng cải tiến.

**Quyết định kể:** Dùng số liệu N7 như kết quả được báo cáo trên ba seed 101, 202, 303; mỗi cấu hình có 66 câu nguyên hàm/tích phân. “Trước sửa” và “sau sửa” thuộc cơ chế targeted loop v2; không lẫn với thế hệ loop v1 lịch sử.

**Câu mẫu S + tần suất + V + O:**
- `Bộ đo | với mỗi cấu hình | tổng hợp | kết quả của ba seed.`
- `Vòng sửa có mục tiêu | trong cả hai cấu hình được báo cáo | tăng | số câu được chấm đúng.`

**Thông điệp chốt:** Trên bộ thử hẹp này, vòng sửa có mục tiêu giúp cải thiện kết quả; vẫn còn lỗi sót.

**Ví dụ cụ thể / dữ liệu chiếu:**

| Cấu hình | Trước sửa | Sau tối đa một lượt sửa | Thời gian trước → sau |
| --- | ---: | ---: | ---: |
| Tuần tự | 55/66 | 65/66 | 182,6 → 223,8 giây |
| Song song | 63/66 | 65/66 | 148,4 → 186,2 giây |

**Hình và nhịp chuyển:** Khi dựng deck, dùng biểu đồ cột ghép bản địa, trục từ 0 đến 66, nhãn rõ trước/sau; để thời gian ở chú thích. Nguồn ghi không quan sát câu thoái hóa trong sáu lượt cuối. Chuyển: “Quy trình này đến tay giáo viên qua hội thoại như thế nào?”

**Bằng chứng / đánh giá:** N7 §§3–5, runtime `3cd28cd`, nhãn proxy `nghi/claude-haiku-5.5`. Hai lượt seed 101 hoàn tất sau tiếp tục checkpoint. Biên nhận Windows được báo cáo dẫn tới nhưng chưa được mở lại trong nhiệm vụ này.

**Giới hạn:** 65/66, khoảng 98,5%, không phải độ chính xác mọi môn hay hiện trạng của mọi bản app. Mỗi cấu hình còn một câu sai không bị cờ. Baseline 50/66 là tham chiếu lịch sử; dưới contract v2 chặt hơn, single-shot chỉ vượt 1/3 seed, nên không ghép thành so sánh nhân quả trực tiếp với bốn ô trên.

## Slide 16 — Hội thoại đi qua công cụ có ràng buộc

**Mục đích:** Giải thích conversational agent như cách truy cập quy trình có sẵn.

**Trụ CT:** Trừu tượng hóa ý định; phân rã hiểu–lập bước–thực thi; thuật toán quan sát kết quả.

**Quyết định kể:** Bộ định tuyến cục bộ xử lý trường hợp được hỗ trợ; thông điệp cần hiểu ngữ nghĩa mới đi tới model. Model trả khung mục tiêu và tham số; code đối chiếu khả năng hiện có, gắn ID/trạng thái thật và chuyển tới handler của React. Hành động cần xác nhận vẫn theo cửa xác nhận hiện có.

**Câu mẫu S + tần suất + V + O:**
- `Model hội thoại | với mỗi lượt cần diễn giải | đề xuất | mục tiêu và tham số.`
- `Bộ thực thi | trước mỗi hành động | kiểm tra | khả năng, trạng thái và quyền thực hiện.`

**Thông điệp chốt:** Hiểu một câu nói và thực hiện thành công một thao tác là hai việc cần bằng chứng riêng.

**Ví dụ cụ thể:** “Soạn theo cấu hình hiện tại” dẫn tới yêu cầu sinh đề qua thao tác nghiệp vụ và xác nhận; lời model nói “đã tạo” không phải biên nhận có job mới.

**Hình và nhịp chuyển:** Thông điệp → mục tiêu có cấu trúc → kiểm ràng buộc → công cụ → kết quả quan sát; thêm nhánh hỏi lại. Chuyển: “Điều gì giữ cho các lượt hội thoại không làm nhầm đề?”

**Bằng chứng / đánh giá:** N2, semantic interpreter và system flow; N9, contracts/workflow behavior. Context intake của main dùng metadata tài liệu, không tự đính kèm nội dung tệp tải lên cho interpreter.

**Giới hạn:** Đây là mô tả kiến trúc ở mốc đọc, không chứng minh mọi adapter đã chạy bằng model thật. Trợ lý hội thoại và MAS học thuật có hợp đồng/model riêng; không dùng số đo của một bên thay bên còn lại.

## Slide 17 — Hành động theo đúng phiên làm việc

**Mục đích:** Cho thấy giá trị của hội thoại có trạng thái, không phải một chuỗi prompt rời rạc.

**Trụ CT:** Nhận diện mẫu tham chiếu “này/vừa rồi”; trừu tượng hóa workspace, revision và tác vụ chờ; thuật toán chống dữ liệu cũ.

**Quyết định kể:** Workspace là phiên đề đang thao tác; revision là phiên bản nội dung. Bước phụ thuộc phải đợi kết quả đã quan sát của bước trước và kiểm lại các ràng buộc này. Một lời đồng ý chỉ có nghĩa khi khớp thao tác đang chờ, còn hạn và đúng trạng thái.

**Câu mẫu S + tần suất + V + O:**
- `Trợ lý | sau mỗi bước phụ thuộc đã có kết quả | cập nhật | căn cứ cho bước kế tiếp.`
- `Bộ kiểm | khi phiên làm việc không còn khớp | từ chối | hành động dựa trên trạng thái cũ.`

**Thông điệp chốt:** Một cuộc hội thoại hữu ích phải biết hành động nào vẫn còn hợp lệ.

**Ví dụ cụ thể:** Kịch bản tự tạo: (1) “Đề Toán 12 theo khung THPT, chủ đề đạo hàm”; (2) “Chỉ xem cấu trúc, chưa soạn”; (3) “Soạn theo cấu hình này” mở xác nhận. Nếu người dùng chuyển sang đề khác trong lúc xử lý, kết quả muộn không được tự áp cấu hình hoặc hành động vào đề mới.

**Hình và nhịp chuyển:** Bốn lượt có một mũi tên kết quả muộn bị chặn tại ranh giới workspace. Chuyển: “Cùng nguyên tắc phiên bản đó cũng áp dụng ở cửa xuất đề.”

**Bằng chứng / đánh giá:** N9, các cơ chế kiểm toàn thông điệp, ràng buộc xác nhận và xử lý kết quả muộn; N2, thông tin workspace/lifecycle mà model được nhận. Checkpoint live chat ngày 27/11 ghi bốn workflow remote thành công trong tám lần gọi upstream được giữ lại, đồng thời có một timeout; không có sinh đề, duyệt hoặc xuất đề thật trong phép kiểm đó. Đánh giá phù hợp cho kịch bản này gồm phủ định, xác nhận hết hạn, gửi trùng, đổi phiên và kết quả về muộn.

**Giới hạn:** Kịch bản chưa được chạy mới trong nhiệm vụ này. N9 có bộ offline dùng ý định đúng được gán sẵn; vượt bộ đó không đồng nghĩa model hiểu đúng các câu tự do ở trên.

## Slide 18 — Duyệt và xuất đúng phiên bản của đề

**Mục đích:** Khép đường đi từ bản nháp máy tới tài liệu giáo viên đồng ý dùng.

**Trụ CT:** Trừu tượng hóa bản được duyệt; thuật toán kiểm tính nhất quán trước xuất.

**Quyết định kể:** Phê duyệt gắn với revision và dấu vân tay nội dung, tức giá trị nhận diện nội dung cụ thể. Sửa đề làm phê duyệt cũ mất hiệu lực; xuất kiểm lại bản được duyệt. Tách đề học sinh khỏi khóa riêng của giáo viên.

**Câu mẫu S + tần suất + V + O:**
- `Bộ xuất | trước mỗi lần xuất theo luồng này | đối chiếu | phiên bản và dấu vân tay được duyệt.`
- `Một lần sửa nội dung | khi tạo revision mới | làm mất hiệu lực | phê duyệt cũ.`

**Thông điệp chốt:** Phê duyệt cần chỉ rõ nội dung nào đã được duyệt.

**Ví dụ cụ thể:** Giáo viên duyệt bản r1 rồi sửa một câu thành r2. Biên nhận r1 không đủ để xuất r2. PDF còn cần preview đã biên dịch sẵn; không mặc định mọi kiểu xuất đều cần PDF.

**Hình và nhịp chuyển:** r1 → duyệt; r2 → cần duyệt lại → xuất. Chuyển: “Những cửa này chứng minh điều gì, và còn thiếu phép đo nào?”

**Bằng chứng / đánh giá:** N2, approval/export; N3, phân biệt ready với approved. Delta `1ace642` cho phép PDF được mở từ chat cũng được tính vào trạng thái đã mở preview của UI.

**Giới hạn:** API phê duyệt kiểm phiên bản/hash/source nhưng không buộc preview phải được mở. Trạng thái UI đã mở preview cũng không chứng minh giáo viên thực sự xem kỹ; không dùng nó làm chứng nhận nội dung hoặc bố cục.

## Slide 19 — Đánh giá riêng từng lời khẳng định

**Mục đích:** Trình bày bằng chứng tích cực cùng các phần chưa đạt, giữ đúng mẫu số và loại phép đo.

**Trụ CT:** Phân rã tiêu chí; nhận diện nguyên nhân lỗi; vòng thiết kế–đo–phân tích.

**Quyết định kể:** Tách kiểm hợp đồng, truy xuất, nội dung, hoàn tất toàn luồng, trải nghiệm và tài nguyên. Các lượt lỗi vẫn thuộc mẫu số. “Hoàn tất” trong từng phép đo phải nói rõ tới bước nào.

**Câu mẫu S + tần suất + V + O:**
- `Nhóm đánh giá | trong mỗi phép so sánh | báo | cả kết quả và phạm vi được kiểm.`
- `Bộ thống kê | với mỗi lượt thất bại | giữ | lượt đó trong mẫu số hoàn tất.`

**Thông điệp chốt:** Một điểm cao ở một tầng không thay thế bằng chứng của tầng khác.

**Ví dụ cụ thể / nội dung chiếu:**

| Câu hỏi đánh giá | Bằng chứng đang có | Điều chưa chứng minh |
| --- | --- | --- |
| Ranh giới Solver có được giữ? | N4 ghi 21 test mô phỏng qua trên ba tệp | Không hé khóa qua nghĩa của đề/hình |
| Sửa có mục tiêu giúp gì? | N7 báo 65/66 ở mỗi cấu hình sau sửa | Độ đúng tổng quát, đa chủ đề |
| Luồng có/không RAG hoàn tất tới đâu? | N8: 3/12 lượt tới tệp TEX cuối; PDF đều compile_failed | 12 lượt hoàn tất in được |
| Hội thoại được kiểm ở tầng nào? | N9 có 197 bản ghi/kịch bản offline với ý định gán sẵn | Độ chính xác ngữ nghĩa của model trên người dùng mới |

**Hình và nhịp chuyển:** Một bảng bằng chứng ngắn; làm nổi 3/12 và “ý định gán sẵn”. Chuyển sang vòng cải tiến cuối cùng.

**Bằng chứng / đánh giá:** N4, N7, N8 §5–6, N9 phần evaluation. E-R4 có 12 lượt thực gọi model; đánh giá nội dung bằng model chấm mù được ghi rõ không phải chuẩn vàng chuyên gia. Trong N8, 6/9 lượt thất bại được quy cho hợp đồng Solver P3.

**Giới hạn:** Kết quả RAG và kết quả ba-seed dùng bộ thử, điều kiện và môi trường khác nhau; không gộp thành một điểm ASTRA. Một số lỗi đã có commit sửa sau phép đo, nhưng chưa có replay ở đây để cập nhật tỷ lệ. Thời gian giáo viên sửa, đa dạng theo họ và chi phí thực trả mỗi đề được duyệt còn thiếu đối chứng phù hợp.

## Slide 20 — Bốn trụ CT khép thành vòng cải tiến

**Mục đích:** Trả lời câu hỏi cuối kỳ: CT đã làm thay đổi cách nhóm giải bài toán ra sao?

**Trụ CT:** Cả bốn trụ, quay lại những quyết định cụ thể đã giải thích.

**Quyết định kể:** Chốt bốn kết nối: phân rã tạo bước intake và vai trò; nhận diện mẫu tạo cấu trúc đề và họ câu; trừu tượng hóa tạo slot, context và revision; thuật toán nối các bước, sửa đúng mục tiêu và dừng có giới hạn. Kết quả đo tạo câu hỏi cho lần thiết kế tiếp theo.

**Câu mẫu S + tần suất + V + O:**
- `Nhóm | sau mỗi phép đo có lỗi | điều chỉnh | giả thuyết thiết kế cần kiểm tiếp.`
- `Nhóm | với mỗi kết luận trong bài trình bày | nêu | bằng chứng và giới hạn.`

Đây là cam kết về cách phân tích và trình bày, không phải tuyên bố toàn bộ quy trình thực nghiệm đã hoàn tất.

**Thông điệp chốt:** Giá trị của CT nằm ở những quyết định có lý do và có thể kiểm lại.

**Ví dụ cụ thể:** Hai phương án 66/3 và 22 có hình thức khác nhưng cùng giá trị. N7 ghi đây là một lỗi còn sót. Bước cải tiến hợp lý là thiết kế phép kiểm tính duy nhất theo giá trị cho phạm vi hỗ trợ, rồi đánh giá lại trên tập rộng hơn.

**Hình và nhịp kết:** Một vòng “thiết kế → triển khai → đo → phân tích” với bốn quyết định đặt cạnh đúng chỗ. Kết bằng câu: “ASTRA giúp nhóm biến yêu cầu mơ hồ thành những bước và điều kiện có thể kiểm chứng.”

**Bằng chứng / đánh giá:** N7 §5 nêu lỗi sót cụ thể; N3 cho thấy review độc lập giúp sửa cách giải thích; N5 cung cấp mạch CT. Bước đánh giá tiếp theo nên ưu tiên nhãn nội dung độc lập, replay lỗi toàn luồng và đối chứng mutation/augmentation.

**Giới hạn:** Các bước tiếp theo là đề xuất, chưa phải việc đã làm. Review cách hiểu không thay review nội dung; model đồng ý không thay chuẩn vàng; tích hợp ở nhánh không thay bằng chứng chạy từ giao diện.

---

## Ghi chú ghép deck và kiểm lời nói

1. Giữ một hình mang ý chính trên mỗi slide. Xen kẽ sơ đồ đầu vào/đầu ra, cây phân rã, hội thoại, phóng to cell, đồ thị phụ thuộc và biểu đồ đo; không biến mọi slide thành các ô chữ giống nhau.
2. Slide 09–10 phải hiện nhãn **ĐỀ XUẤT — CHƯA CÓ ĐỐI CHỨNG**. Phần intake MAS phải hiện nhãn **HỢP ĐỒNG ĐỘC LẬP; TÍCH HỢP UI Ở NHÁNH TẠI MỐC NGUỒN** khi có nguy cơ người nghe hiểu là đã nối xong.
3. Slide 15 phải hiện ba seed, 66 câu/cấu hình, chủ đề thử hẹp, nguồn N7 và hai seed 101 tiếp tục checkpoint. Đừng chỉ chiếu số 98,5%.
4. Slide 19 phải nói rõ 3/12 là hoàn tất tới TEX, không phải PDF hoặc xuất bản đã duyệt. Chỉ số khớp Solver không đổi tên thành độ đúng chuyên gia.
5. Các nhãn `ready`, `completed`, `approved` cần được đọc cùng chủ thể: kế hoạch sẵn sàng có cảnh báo, job hoàn tất kỹ thuật, Reviewer đồng ý hay giáo viên duyệt. Chúng không thay thế nhau.
6. Không đưa giá API hoặc nhãn model trong báo cáo thành thông tin thị trường hiện tại. Không dùng mục tiêu ≥95% hay khoảng 2.000 đồng/đề của đề xuất ban đầu như kết quả thực đo.
7. Bài nói và bản deck cần khai báo AI hỗ trợ theo quy định môn học; thành viên nhóm cần đọc, kiểm nguồn và giải thích được nội dung trước khi nộp. Bản nháp này chưa được thành viên nhóm duyệt từng dòng.

## Phạm vi công việc của bản nháp này

Đã đọc AGENTS của workspace và ASTRA; bản kiểm kê, cold-read, delivery notes và receipt; kế hoạch CT/MVP, hợp đồng intake, báo cáo benchmark và tài liệu hội thoại tại các mốc Git nêu trên; đối chiếu lịch sử các thay đổi liên quan. Không chạy lại ASTRA, provider, benchmark, trình biên dịch hoặc giao diện. Không mở biên nhận benchmark Windows. Không sửa mã sản phẩm, nguồn ASTRA hoặc dữ liệu giáo viên. Đầu ra duy nhất là tệp Markdown này; không commit, push hoặc merge.
