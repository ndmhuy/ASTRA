# ASTRA — Phần A: Từ bài toán đến cách chia việc

Bản nháp 01/12/2026 · Đúng 4 slide · Dành cho người nghe không biết lập trình.

Đã biên tập theo `review-teacher.md`, `review-ct-lecturer.md`, `review-cold-read.md`, `review-evidence.md` và hai ghi chú `ASTRA-CT-input-evidence.md`, `ASTRA-CT-agent-evidence.md`. Không chuyển kết quả của Lecturing thành tính năng hoặc thành tích ASTRA. Mốc nguồn ASTRA: lõi `dda6666`, thay đổi giao diện `1ace642` ngày 30/11/2026; không khẳng định trạng thái triển khai mới.

Slide 01 tự chứa bài toán, đặc tả có kiểu dữ liệu và cặp ví dụ vào/ra. Các slide sau mở rộng ví dụ, phạm vi và cách chia việc. Các câu mẫu chỉ nói về cấu trúc trong nguồn hoặc những ví dụ được chỉ rõ, không phải thống kê hành vi giáo viên. Hai luồng ở slide 03 có nhãn và dữ liệu bàn giao riêng.

## Slide 01 — Giáo viên cần cả đề và phần để kiểm lại

**Nội dung chiếu — bài toán bằng bốn dòng:**

> Giáo viên cần một đề bám đúng môn, nội dung và cấu trúc đã chọn.  
> Đầu vào là yêu cầu bằng lời, khung đề và tài liệu tham khảo nếu có.  
> Việc cần làm là soạn câu hỏi, tìm đáp án và chỉ ra phần chưa chắc chắn.  
> Đầu ra mong muốn gồm đề học sinh, đáp án/lời giải riêng và danh sách cần xem lại.

**Đặc tả vào/ra có kiểu dữ liệu — mô hình bài toán:**

| Vào | Ra |
| --- | --- |
| `yeuCau: String`; `mon: String`; `lop: Integer`; `chuDe: List<String>`; `khungDe: KhungDe`; `taiLieu: List<TaiLieu>` | `BanNhap {deHocSinh: List<CauHoi>, dapAn: List<DapAn>, loiGiai: List<LoiGiai>, canXemLai: List<PhatHien>}` **hoặc** `CanLamRo {vanDe: List<String>}` |

`String` là văn bản; `Integer` là số nguyên; `List` là danh sách; `Record` là nhóm thông tin. Khung đề giữ loại câu, số câu và thời lượng nếu đã chọn. Đây là đặc tả khái niệm, không phải tên trường giao tiếp thực tế của ứng dụng.

**Kiểu dữ liệu bên trong — ghi chú đặc tả, không chiếu toàn bộ:**

- `KhungDe = {cacPhan: List<PhanDe>, thoiLuongPhut: Optional<Integer>}`.
- `PhanDe = {phan: Integer, loaiCau: String, soCau: Integer, soLuaChon: Optional<Integer>, soY: Optional<Integer>}`. Các trường lần lượt ghi số phần, dạng câu, số câu, số lựa chọn và số ý nếu có.
- `TaiLieu = {maNguon: String, tenTep: String, noiDungDocDuoc: String, phanDocThieu: List<String>}`. Danh sách `taiLieu` có thể rỗng; ghi nhận phần đọc thiếu không tự chứng minh đã đọc đủ về nội dung.

`Optional<T>` nghĩa là có giá trị kiểu T hoặc chưa chọn/không áp dụng. Với ví dụ một câu: phần 1, dạng trắc nghiệm, số câu 1, số lựa chọn 4; số ý không áp dụng, thời lượng chưa chọn và danh sách tài liệu rỗng. Đây vẫn là các kiểu được đặt cho mô hình bài toán, không phải cấu trúc giao tiếp đã được nghiệm thu của ứng dụng.

**Cặp ví dụ vào → ra — TỰ TẠO, THU NHỎ MỘT CÂU:**

**Vào:** “Soạn một câu trắc nghiệm ôn tập Toán cho lớp 12 về giá trị đạo hàm, bốn lựa chọn”; không có tài liệu đính kèm.  
**Ra:** I.1 — Cho f(x) = 2x². Tính f′(2). A. 2; B. 4; C. 8; D. 16. **Riêng giáo viên:** đáp án C; f′(x) = 4x nên f′(2) = 8. **Cần xem lại:** ví dụ chưa qua quy trình kiểm ASTRA.

**Một thông điệp chốt:** ASTRA hướng tới một gói bản nháp để giáo viên xem xét trước khi dùng.

**Câu S + tần suất + V + O:** “Các câu Phần I trong khung Toán đang xét luôn có bốn lựa chọn A–D.” Cấu trúc lặp ở cả 12 vị trí Phần I trong mô hình nguồn. **Vì cấu trúc này lặp lại, mô hình đầu vào giữ dạng câu và bước kiểm đối chiếu đủ bốn lựa chọn ở đầu ra.** “Luôn” chỉ nói về khung có ràng buộc này, không bảo đảm mọi câu AI viết đều hợp lệ.

**Ánh xạ CT:** **Trừu tượng hóa định nghĩa bài toán:** chuyển bốn dòng bằng lời thành dữ liệu có tên/kiểu và kết quả cần có. Giữ môn, phạm vi, cấu trúc để đối chiếu; tạm gác cách diễn đạt khi chỉ kiểm cấu trúc. Khi giải vẫn dùng đầy đủ câu hỏi. Xác định bài toán không phải trụ CT thứ năm.

**Hình:** Bốn dòng bài toán ở trên; dưới trái là Vào/Ra có chú giải kiểu; dưới phải là ví dụ với phần học sinh và phần riêng của giáo viên. Nhãn cạnh ví dụ: **TỰ TẠO — KHÔNG PHẢI KẾT QUẢ CHẠY ỨNG DỤNG**. Slide này phải hiện đủ cả ba khối, không dời đặc tả hoặc ví dụ sang slide khác để thay thế.

**Ghi chú người nói:** “Yêu cầu một câu cần cho ra đúng câu ấy, kèm đáp án và lời giải để giáo viên xem xét. Bảng vào/ra nói rõ phải giữ gì. Đây là ví dụ giải thích bài toán, chưa chứng minh ứng dụng đã xuất một đề đầy đủ.”

**Bằng chứng / trạng thái:** Theo review CT F01/F03, nhận xét giáo viên và cold-read. Mẫu bốn lựa chọn có trong `ASTRA@dda6666:src/exam_baseline/thpt/models.py`, các lớp `Request` và `Question`; review-evidence đối chiếu cùng cấu trúc. Ví dụ được tự tạo và kiểm phép tính, không gọi model. Khung Toán main được xét có 90 phút, 22 câu; ví dụ một câu không chứng minh luồng ấy hỗ trợ đề một câu hoặc đã xuất trọn gói.

## Slide 02 — Một yêu cầu, một đầu ra tương ứng

**Nhãn phải hiện trên slide:** **VÍ DỤ TỰ TẠO — BÀI TOÁN THU NHỎ MỘT CÂU**.

**Nội dung chiếu — cặp đầu vào → đầu ra:**

| Đầu vào của giáo viên | Đầu ra minh họa tương ứng |
| --- | --- |
| “Soạn **một câu trắc nghiệm ôn tập Toán cho lớp 12**, về tính giá trị đạo hàm; có **bốn lựa chọn**.” | **Đề học sinh — Câu I.1:** Cho f(x) = 2x². Tính f′(2). **A.** 2; **B.** 4; **C.** 8; **D.** 16. |
| Khung minh họa: một phần trắc nghiệm, một câu, bốn lựa chọn. Chưa đặt thời lượng. | **Riêng giáo viên — Câu I.1:** Đáp án **C**. Lời giải: f′(x) = 4x, nên f′(2) = 8. |
| Không có tài liệu đính kèm. | **Cần xem lại — Câu I.1:** Ví dụ này chưa qua quy trình giải và rà soát của ASTRA. |

**Một thông điệp chốt:** Yêu cầu một câu phải đi với đúng một câu, bảng đáp án và lời giải của chính câu đó.

**Câu S + tần suất + V + O:** “Các lời giải trong hai ví dụ này luôn lấy đạo hàm rồi thay x = 2.” Ví dụ trên cho 8; ví dụ đối chiếu tự tạo f(x) = 3x² cho f′(x) = 6x và f′(2) = 12. **Vì cùng hai bước giải lặp ở 2/2 ví dụ, ta mô tả chung bằng f(x) = ax², a thuộc {2, 3}, rồi tính f′(2) = 4a; vẫn tính đáp án riêng cho từng câu.** Đây là quan sát trong hai ví dụ tự tạo, không phải thống kê đề thi thật.

**Ánh xạ CT:** **Nhận diện mẫu → trừu tượng hóa:** chỉ ra cùng bước giải ở hai trường hợp rồi thay hệ số riêng bằng tham số a. Địa chỉ I.1 nối câu ở bảng với đúng đáp án và lời giải. Mô hình họ câu dùng để giải thích, chưa phải hệ thống tự tạo biến thể đã nghiệm thu.

**Hình:** Hai vùng nối bằng mũi tên; bên phải chia rõ phần học sinh và phần riêng của giáo viên. Dùng cùng địa chỉ **I.1** trên câu hỏi, đáp án, lời giải và ghi chú cần xem lại. Dòng cảnh báo là chú thích của ví dụ, không giả làm thông báo đang có trên giao diện.

**Ghi chú người nói:** “Đầu vào và đầu ra cùng nói về một câu. Khi đổi 2x² thành 3x², hai bước giải giữ nguyên nhưng kết quả đổi. Phần chung giúp mô tả một họ câu; đáp án vẫn phải gắn với từng câu cụ thể.”

**Bằng chứng / trạng thái:** Ví dụ được tự tạo theo gợi ý của review CT, phép tính kiểm trực tiếp: f′(2) = 4 × 2 = 8; bốn giá trị lựa chọn phân biệt. Không gọi model hoặc chạy ASTRA để tạo ví dụ. Khung THPT Toán cố định được kiểm kê ở mốc nguồn có 90 phút, 22 câu; ví dụ một câu không chứng minh đường chạy ấy nhận yêu cầu một câu.

## Slide 03 — Đầu vào đi theo hai đường khác nhau

**Nội dung chiếu — hai luồng riêng tại mốc nguồn đã đọc:**

**A. Luồng giao diện ở nhánh chính (main) — ĐÃ ĐỐI CHIẾU MÃ NGUỒN**

**Giao diện gửi yêu cầu và mã tệp đã tải** → **code tạo yêu cầu cho 22 vị trí câu, lấy văn bản tệp đã lưu** → **bộ tìm nguồn bổ sung tài liệu theo vị trí câu** → **bộ soạn nhận yêu cầu của phần đang viết và tài liệu tham khảo**.

Mũi tên thứ nhất chuyển môn, lớp, khung, lời yêu cầu và mã nhận diện tệp. Mũi tên cuối chuyển chủ đề, mục tiêu, mức độ và nguồn của các câu thuộc phần đang soạn. Tài liệu chung không có nhãn phần vẫn có thể được gửi tới mọi phần. **Tệp ma trận ở đường này là văn bản tham khảo; không tự trở thành kế hoạch của bộ MAS.**

**B. Nhánh tích hợp bộ lập kế hoạch MAS — MÃ Ở NHÁNH RIÊNG, CHƯA PHẢI MAIN TẠI MỐC NÀY**

**Các trường đã xác nhận và tệp gốc** → **bộ lập kế hoạch MAS** → **kế hoạch theo phần/câu/ý và các điểm còn thiếu hoặc cần lưu ý** → **bộ chuyển đổi kiểm kế hoạch** → **yêu cầu 22 câu cùng phần kế hoạch liên quan gửi cho bộ soạn**.

MAS ở đây là bộ lập kế hoạch gồm nhiều nhiệm vụ AI. Bộ chuyển đổi lấy chủ đề, mục tiêu, mức độ từ kế hoạch để điền vào yêu cầu theo câu; giữ riêng bốn ý của câu đúng/sai. Bản kế hoạch bị chặn hoặc không tương thích bị từ chối trước khi soạn. Có kế hoạch đủ điều kiện vẫn chưa có nghĩa giáo viên đã duyệt đề. **Không vẽ mũi tên từ luồng A sang MAS như hành vi đang có trên main.**

**Phạm vi ngắn để chiếu:** **Dự kiến: 7 môn THPT + V-ACT. N7 báo cáo benchmark hẹp về nguyên hàm/tích phân THPT; kết quả này không xác nhận ví dụ một câu hay mọi đường giao diện và định dạng.** Danh sách môn và lý do giới hạn để ở ghi chú bên dưới.

**Ghi chú phạm vi đầy đủ, không chiếu toàn bộ:**

- **Dự kiến theo brief:** THPT Toán, Vật lí, Hóa học, Sinh học, Lịch sử, Địa lí, Tiếng Anh và V-ACT, tức định dạng đánh giá năng lực được nêu trong đề xuất.
- **Ngoài phạm vi dự kiến:** Ngữ văn vì trọng tâm không phải trắc nghiệm; Tin học, Công nghệ, Giáo dục kinh tế và pháp luật vì tài liệu tham khảo còn hạn chế.
- **Bằng chứng được báo cáo trong N7:** phép thử hẹp trên nguyên hàm/tích phân THPT. Kết quả không đại diện cho toàn bộ phạm vi dự kiến và không chứng minh ví dụ một câu đã chạy qua ứng dụng.

**Một thông điệp chốt:** Cùng là đầu vào ra đề, nhưng nguồn đang chuyển gì và qua bộ phận nào phải được nói rõ.

**Câu S + tần suất + V + O:** “Bốn câu đúng/sai Phần II trong khung Toán đang xét luôn có bốn ý a–d.” Mẫu này có ở 4/4 vị trí Phần II trong mô hình nguồn. **Vì cấu trúc bốn ý lặp lại, mô hình phải giữ được địa chỉ đến từng ý; bộ chuyển đổi ở nhánh B giữ bốn ý trong câu, không biến chúng thành bốn câu độc lập.**

**Ánh xạ CT:** **Phân rã theo trách nhiệm và dữ liệu bàn giao:** tách nhận yêu cầu, lập yêu cầu theo câu, tìm nguồn và soạn; mỗi bộ phận nhận một đầu vào và trả kết quả đã ghi trên mũi tên. Đường lập kế hoạch ở nhánh B là một cách ghép khác, cần thể hiện riêng để không làm người nghe tưởng đã có trên main.

**Hình:** Hai làn A/B, có đầu vào và đầu ra ghi trên từng mũi tên. Làn A dùng nét liền, làn B viền đứt và nhãn “nhánh tích hợp”. Đặt nhãn phạm vi ngắn ở dải cuối; danh sách đầy đủ để ở ghi chú. Không thêm tên tệp hoặc mã nội bộ vào hình chính.

**Ghi chú người nói:** “Ở main đã đọc, văn bản tải lên là tài liệu tham khảo; nhánh khác mới chuyển kế hoạch từ tệp gốc sang yêu cầu theo câu. N7 báo cáo một phép thử hẹp, chưa nghiệm thu ví dụ một câu hoặc mọi định dạng qua giao diện.”

**Ghi chú bổ sung — định dạng tệp chỉ là phạm vi khai báo/đề xuất:** Đề xuất ban đầu nêu yêu cầu bằng lời, đề mẫu, ngân hàng câu, ma trận và tài liệu, nhưng không chốt đuôi tệp cho mọi loại đầu vào. Cấu hình nhận tệp tại mốc nguồn khai báo **PDF, DOCX, TXT, MD, CSV, JSON**; đường dòng lệnh khai báo kế hoạch **JSON** và mẫu **LaTeX (.tex)**. Đầu ra được đề xuất gồm **PDF** để in, bản sửa được **DOCX, HTML hoặc LaTeX**; kế hoạch ban đầu còn để mở lựa chọn định dạng. Đây là danh mục của từng tài liệu/cấu hình, không phải kết quả nghiệm thu từng đường đọc hoặc xuất. Giữ chi tiết này ở ghi chú để slide chính dễ đọc.

**Bằng chứng / trạng thái:** Phạm vi môn học theo brief bổ sung ngày 01/12/2026; lý do loại trừ là giới hạn của đề xuất, không phải nhận định các môn ấy không thể làm trắc nghiệm. Luồng A: `ASTRA@dda6666:src/exam_baseline/ui/jobs.py`, các bước `resolve`, `resolve_request`, lấy và gắn nguồn; đối chiếu inventory và review-evidence E7. Luồng B: nhánh `3220e4e` của PR #88, `ui/mas_planning.py` và `thpt/mas_context.py`; chưa thuộc `1ace642` theo review-evidence. Danh mục tệp: `resources/input_documents_v1.json`, report §15 và `docs/mvp-plan.md` §2. N7 là `ASTRA@1ace642:docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md`, báo cáo kết quả của runtime `3cd28cd` trên bộ nguyên hàm/tích phân hẹp; biên nhận gốc chưa được mở để kiểm độc lập. Kết quả được dẫn lại, không phải phép chạy mới hay nghiệm thu toàn bộ ứng dụng. Không có phép chạy giao diện hoặc thử tệp mới trong lần biên tập này.

## Slide 04 — Mẫu chung dẫn tới mô hình và cách chia việc

**Nội dung chiếu — nối rõ ba trụ CT:**

**1. NHẬN DIỆN MẪU — chỉ ra phần lặp trong dữ liệu nguồn**

Trong yêu cầu Toán của mốc nguồn, cả **22 vị trí câu** đều có chủ đề, mục tiêu và mức độ. Phần I có 12 vị trí trắc nghiệm; Phần II có bốn vị trí đúng/sai, mỗi vị trí chứa bốn ý; Phần III có sáu vị trí trả lời ngắn. Đây là cấu trúc được ghi và kiểm trong mã nguồn, không phải thống kê mọi đề thi.

**Câu S + tần suất + V + O:** “Các vị trí câu trong mô hình Toán đang xét luôn mang chủ đề, mục tiêu và mức độ.” **Vì ba thông tin này lặp ở cả 22 vị trí, ta dùng một mẫu bản ghi chung cho yêu cầu câu hỏi, có thêm địa chỉ để phân biệt từng câu và ý.** Đây là mối nối từ quan sát tới lựa chọn mô hình, không chỉ là nhãn “nhận diện mẫu”.

**2. TRỪU TƯỢNG HÓA — chọn điều cần giữ cho mục đích kiểm**

Mô hình chung giữ **địa chỉ + chủ đề + mục tiêu + mức độ**; cấu trúc phần quyết định số câu và số ý cần có. Khi kiểm số lượng/địa chỉ, tạm gác hệ số và câu chữ cụ thể. Khi soạn, giải hoặc rà soát nội dung, vẫn dùng nguyên câu hỏi và công thức. Đó là lý do cùng một mô hình có thể tổ chức các câu khác nhau mà không đánh đồng đáp án của chúng.

**3. PHÂN RÃ — từ mô hình chung chia thành ba việc có kết quả riêng**

| Việc | Nhận gì? | Bàn giao gì, cho ai? |
| --- | --- | --- |
| Làm rõ và lập yêu cầu theo câu | Lời yêu cầu, khung và tài liệu dùng được | Bảng yêu cầu chuyển cho cả bước soạn và bước đối chiếu. |
| Soạn nội dung | Bảng yêu cầu và tài liệu liên quan | Bản câu hỏi chuyển cho bước giải và rà soát. |
| Giải và đối chiếu | Bản câu hỏi, bảng yêu cầu và các kết quả giải cần so sánh | Đáp án, lời giải, danh sách cần xem lại chuyển cho giáo viên. |

**Mối nối cần nói nguyên ý:** Nhận ra các trường lặp → giữ một mô hình yêu cầu chung → dựa vào đầu vào và đầu ra của mô hình để chia việc. Bảng trên là phân rã chức năng của bài toán; đường thực thi main và nhánh kế hoạch đã được tách ở slide 03.

**Một thông điệp chốt:** Mẫu chung giúp chọn mô hình; mô hình làm rõ trách nhiệm và dữ liệu cần chuyển giữa các việc.

**Ánh xạ CT:** **Nhận diện mẫu → trừu tượng hóa → phân rã**, với lý do ở từng mũi tên như trên. Đây là cách phân tích thiết kế của bài nói, không khẳng định thứ tự lịch sử nhóm đã nghĩ ra các thành phần. Phần sau mới xét thiết kế thuật toán: thứ tự xử lý, điều kiện sửa và dừng.

**Hình:** Ba khối “22 vị trí có trường chung” → “một mẫu yêu cầu theo câu” → “ba việc và dữ liệu bàn giao”. Ghi trên hai mũi tên: “giữ phần lặp cần kiểm” và “chia theo kết quả phải tạo”. Dưới khối thứ ba, vẽ bảng yêu cầu tới cả soạn và đối chiếu; bản câu hỏi từ soạn tới giải; kết quả tới giáo viên.

**Ghi chú người nói:** “Mẫu ở đây nhìn thấy ngay trong 22 bản ghi yêu cầu. Ta giữ phần chung để có một cách mô tả câu. Mô hình chỉ ra việc nào tạo bảng yêu cầu, việc nào tạo câu và việc nào tạo lời giải, báo cáo cần xem lại.”

**Bằng chứng / trạng thái:** `ASTRA@dda6666:src/exam_baseline/thpt/models.py`, các lớp `Slot`, `Request`, `Question`; review-evidence xác nhận 12 + 4 + 6 và bốn ý mỗi câu Phần II. Phần giữ/bỏ và mối nối giữa các trụ đáp ứng review CT F02/F03/F04; bảng bàn giao xử lý khoảng nối cold-read nêu. Đây là ánh xạ CT dựa trên cấu trúc mã nguồn, không phải phép đo hiệu quả với giáo viên hay bằng chứng mọi đường đã chạy trọn. Một đề đủ cấu trúc vẫn có thể sai nội dung.
