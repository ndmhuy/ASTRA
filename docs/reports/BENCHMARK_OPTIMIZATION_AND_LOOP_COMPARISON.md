# Báo cáo Tối ưu Pipeline THPT & So sánh Loop v1 vs. Targeted Loop v2 (Benchmark 3 Seeds)

**Đây là gì:** Báo cáo tổng hợp các tối ưu kiến trúc/hợp đồng dữ liệu đã triển khai trên pipeline sinh đề Toán THPT của ASTRA, giải thích chi tiết sự khác biệt giữa cơ chế **Loop v1 (lịch sử)** và **Targeted Loop v2 (sau tối ưu)**, và trình bày kết quả đo thực tế đủ **3 seeds (`101, 202, 303` = 66 câu/cấu hình)** không còn số liệu ước tính.  
**Đối tượng đọc:** Thành viên nhóm ASTRA (review PR, ghép slide thuyết trình) và giảng viên đánh giá thực nghiệm môn CSC10014.  
**Ngày lập:** 29/11/2026 · **Phạm vi đo:** Đề chuẩn 22 câu (`12 P1, 4 P2, 6 P3`) chủ đề nguyên hàm/tích phân có kiểm soát; runtime đánh giá `3cd28cd` trên `nghi/claude-haiku-5.5` (đối chiếu với bộ lịch sử `v1` trên `nghi/claude-haiku-4.5` và `nghi/claude-haiku-5.5`).

---

## 1. Những gì đã được tối ưu (Từ `v1` lên `v2` tại commit `3cd28cd`)

So với triển khai lịch sử (`v1`), pipeline mới (`v2`) tích hợp 6 nhóm tối ưu kỹ thuật cốt lõi (các commit từ `1984553` đến `3cd28cd`, xem thêm PR #40 và PR #76):

1. **Song song hóa theo phần & gối đầu Solver (`1984553`):**
   - Tách sinh đề theo từng phần `P1 / P2 / P3`; ở chế độ **Parallel** (`composer_concurrency=3`), 3 Composer chạy đồng thời và kích hoạt ngay `Solver` của phần nào xong trước thay vì chờ cả đề.
2. **Hợp đồng số học chính xác & làm tròn chỉ ở bước cuối (`fadd871`, `19cb159`, `1eb9c71`):**
   - Áp dụng `resources/contracts/numerical_precision_v1.json`: giữ giá trị hữu tỉ (`Fraction`) chính xác xuyên suốt bước trung gian, chỉ làm tròn ở đáp án cuối đúng hàng đề yêu cầu; hỗ trợ cú pháp lũy thừa toán học, phát hiện biến chưa gán giá trị số và phản hồi cụ thể biểu thức lệch.
3. **Nâng cấp kiểm chứng câu Đúng/Sai `P2` & lọc trùng lặp (`b597662`, `4b6b9ed`, `ee20cb1`):**
   - Phân biệt từng mệnh đề `P2` khi kiểm tra trùng lặp; kiểm chứng đẳng thức đa thức `P2` theo hệ số chính xác; gửi đầy đủ mọi mâu thuẫn bằng chứng `P2` cho Solver khi đối chiếu.
4. **Thiết kế lại vòng sửa có mục tiêu — Targeted Loop `v2` (`635d98f`, `9dff4cc`, `51a0b62`):**
   - Thay thế cơ chế gộp cờ mù của `v1` bằng tối đa **1 lượt sửa có mục tiêu** theo quy trách nhiệm nguồn lỗi (`Solver` vs. `Writer`), lưu đủ bằng chứng trước/sau để hiển thị lịch sử sửa cho giáo viên (`fd7bcef`).
5. **Cô lập schema Solver & sửa trạng thái mục kiểm (`1eb9c71`, `51a0b62`):**
   - Cô lập schema đầu ra của Solver và sửa logic lan truyền trạng thái câu/đáp án số phụ thuộc, giảm lỗi định dạng và ngăn báo động giả.
6. **Chuẩn hóa bất biến Reviewer (`3cd28cd`, PR #76):**
   - Chấp nhận các phát hiện có gắn `question_id` hành động được của Reviewer mà không bắt buộc lặp lại mảng tổng hợp thừa; tránh làm sập workflow khi Reviewer đã chỉ đúng ID lỗi.

---

## 2. Khác nhau giữa Loop bản cũ (`v1`) và Targeted Loop sau tối ưu (`v2`)

> **Lưu ý tránh nhầm thuật ngữ:** Trong bảng benchmark có hai khái niệm khác nhau:
> - **Tham số số vòng lặp (`loop=0` vs. `loop=1`):** `loop=0` là trạng thái đề sau lượt đầu tiên (Composer + Solver + Reviewer) *trước khi sửa*; `loop=1` là trạng thái sau tối đa 1 lượt sửa nội dung.
> - **Thế hệ cơ chế Loop (`v1` lịch sử vs. `v2` sau tối ưu):** là cách vòng `loop=1` vận hành bên trong.

| Tiêu chí | Loop bản cũ (`v1` · Trước tối ưu) | Targeted Loop (`v2` · Sau tối ưu) |
| :--- | :--- | :--- |
| **Cách vận hành `loop=1`** | Chạy thêm một lượt **Blind Solver** độc lập và **giữ hợp (union) tất cả cảnh báo**, chưa có cơ chế quy trách nhiệm lỗi để sửa đúng tác nhân. | Chạy **tối đa 1 lượt sửa có mục tiêu** dựa trên phân quy nguồn lỗi:<br>1. **Lỗi quy cho Solver:** chỉ cho **Solver giải lại** trên nội dung đề học sinh (giữ nguyên câu hỏi & khóa gốc của Writer).<br>2. **Lỗi quy rõ cho Writer:** mới **sửa Writer**, sau đó cho **Solver giải độc lập lại** để xác minh. |
| **Bảo toàn câu đúng** | Dễ tạo nhiễu ngược lên câu đã đúng do không tách rạch ròi tác nhân gây lỗi. | Khẳng định bất biến trong runner: mọi câu không nằm trong danh sách sửa (`unchanged`) được giữ nguyên tuyệt đối; **0 câu thoái hóa** trên cả 6 lượt đo 3 seeds. |
| **Vai trò Reviewer & Schema** | Chưa tách sạch hiệu chỉnh schema khỏi content loop. | **Reviewer chỉ chạy 1 lần** trong workflow logic; hiệu chỉnh lỗi schema có giới hạn là cơ chế riêng, không đếm thành vòng lặp nội dung. |
| **Tác động lên độ đúng (`n=66`, 3 seeds)** | **Thoái hóa trên mọi cấu hình:**<br>• Haiku 4.5: Seq `80.3% → 62.1%` (`-12`), Par `78.8% → 72.7%` (`-4`)<br>• Haiku 5.5: Seq `87.9% → 78.8%` (`-6`), Par `81.8% → 69.7%` (`-8`) | **Sửa thành công +12 câu sai, 0 câu thoái hóa (Haiku 5.5):**<br>• Sequence: `83.3% → 98.5%` (`55 → 65/66`, **+10 câu**)<br>• Parallel: `95.5% → 98.5%` (`63 → 65/66`, **+2 câu**) |
| **Tác động lên báo động thừa (FP)** | **Tăng mạnh:** H4.5 Seq `2 → 18`; H5.5 Seq `9 → 19`, Par `5 → 18`. | **Giảm mạnh về gần 0:** H5.5 Seq `4 → 2`; H5.5 Par **`1 → 0`** (0 báo động giả trên 66 câu) và gỡ thêm 3 cờ workflow Reviewer ở seed 101. |
| **Chi phí biên của vòng sửa** | Tăng `+35s` đến `+76s`/lượt nhưng làm giảm độ chính xác. | TB `+40.3s / +18.5k token` (Sequence) và `+36.8s / +22.3k token` (Parallel) để đạt `98.5%` độ đúng. |

---

## 3. Kết quả Benchmark đo thực tế đầy đủ 3 Seeds (`101, 202, 303` = 66 câu)

Toàn bộ các số dưới đây là **đo thực tế 100%** (không còn hàng ngoại suy ước tính).

### 3.1. Tiến hóa 5 cấu hình — Haiku 5.5 Kiến trúc mới (`v2`, commit `3cd28cd`)

| Cấu hình | Format + PDF | Đúng / 66 | Tỷ lệ đúng | Sai | Sai bị cờ | Đúng bị cờ (FP) | Giây TB / lượt | Token TB / lượt |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **1. Baseline** *(tham chiếu 3 seeds lịch sử)* | 100% (3/3)\* | 50/66 | 75.8% | 16 | — *(không Solver)* | — | 93.3 ± 17.9 | 9,792 ± 228 |
| **2. Sequence (`loop=0`, trước sửa)** | 100% (3/3) | 55/66 | 83.3% | 11 | 10/11 (90.9%) | 4 | 182.6 ± 11.9 | ≥ 126,372 |
| **3. Parallel (`loop=0`, trước sửa)** | 100% (3/3) | 63/66 | 95.5% | 3 | 2/3 (66.7%) | 1 | **148.4 ± 26.8** *(-18.7%)* | 139,002 ± 12,973 |
| **4. Sequence + Targeted Loop (`v2`)** | 100% (3/3) | **65/66** | **98.5%** | **1** | 0/1 | 2 | 223.8 ± 38.7 | ≥ 144,887 |
| **5. Parallel + Targeted Loop (`v2`)** | 100% (3/3) | **65/66** | **98.5%** | **1** | 0/1 | **0** | **186.2 ± 28.1** *(-16.8%)* | 161,344 ± 14,327 |

*\*Ghi chú Baseline trên contract số học chặt của `v2` (`retries=0`):* Khi áp hợp đồng kiểm tra receipt phân số chính xác không có retry/Solver, single-shot Baseline chỉ vượt qua **1/3 seeds** (seed 101: `17/22`, `74.3s`, `12,049 tok`); seed 202 (5 lỗi tính phân số) và seed 303 (1 lỗi tính phân số) bị validator từ chối.

### 3.2. Chi tiết từng seed (`v2`, Haiku 5.5)

| Cấu hình | Seed | Cách hoàn tất | `L0` Đúng | `L1` Đúng | Câu Loop sửa được | Thoái hóa | `L1` FP | Giây `L1` | Token `L1` |
| :--- | ---: | :--- | ---: | ---: | :--- | ---: | ---: | ---: | ---: |
| Sequence | 101 | Tiếp tục checkpoint | 21/22 | 21/22 | `[]` | 0 | 1 | 206.7 | ≥ 140,928 |
| Sequence | 202 | Chạy mới, đạt lần đầu | 22/22 | 22/22 | `[]` | 0 | 1 | 196.5 | 134,861 |
| Sequence | 303 | Chạy mới, đạt lần đầu | 12/22 | **22/22** | **+10** (`P1-1, 3..8, 10..12`) | 0 | 0 | 268.1 | 158,871 |
| Parallel | 101 | Tiếp tục checkpoint | 22/22 | 22/22 | `[]` *(gỡ 3 cờ Reviewer)* | 0 | 0 | 203.3 | 144,896 |
| Parallel | 202 | Chạy mới, đạt lần đầu | 21/22 | **22/22** | **+1** (`P2-4`) | 0 | 0 | 201.5 | 171,099 |
| Parallel | 303 | Chạy mới, đạt lần đầu | 20/22 | **21/22** | **+1** (`P1-3`) | 0 | 0 | 153.7 | 168,038 |

### 3.3. Đối chiếu lịch sử 3 seeds (`v1`, `n = 66` · Haiku 4.5 & Haiku 5.5)

| Cấu hình (`v1`) | Model | Format + PDF | Đúng / 66 | Tỷ lệ | Sai | Sai bị cờ | Đúng bị cờ (FP) | Giây TB | Token TB |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | Haiku 4.5 | 100% (3/3) | 48/66 | 72.7% | 18 | — | — | 81.3 ± 18.1 | 13,466 ± 3,422 |
| | Haiku 5.5 | 100% (3/3) | 50/66 | 75.8% | 16 | — | — | 93.3 ± 17.9 | 9,792 ± 228 |
| Sequence (`L0`) | Haiku 4.5 | 100% (3/3) | 53/66 | 80.3% | 13 | 11 (84.6%) | 2 | 183.5 ± 14.8 | 66,099 ± 1,183 |
| | Haiku 5.5 | 100% (3/3) | 58/66 | 87.9% | 8 | 7 (87.5%) | 9 | 193.1 ± 16.1 | 70,540 ± 1,770 |
| Parallel (`L0`) | Haiku 4.5 | 100% (3/3) | 52/66 | 78.8% | 14 | 13 (92.9%) | 9 | 100.5 ± 19.8 | 67,084 ± 6,073 |
| | Haiku 5.5 | 100% (3/3) | 54/66 | 81.8% | 12 | 11 (91.7%) | 5 | 114.4 ± 24.0 | 69,444 ± 2,233 |
| Seq + Loop (`v1`) | Haiku 4.5 | 100% (3/3) | 41/66 | 62.1% | 25 | 25 (100.0%) | 18 | 233.7 ± 12.5 | 72,898 ± 5,963 |
| | Haiku 5.5 | 100% (3/3) | 52/66 | 78.8% | 14 | 12 (85.7%) | 19 | 237.9 ± 24.1 | 71,496 ± 9,478 |
| Par + Loop (`v1`) | Haiku 4.5 | 100% (3/3) | 48/66 | 72.7% | 18 | 16 (88.9%) | 8 | 176.2 ± 5.2 | 71,707 ± 10,363 |
| | Haiku 5.5 | 100% (3/3) | 46/66 | 69.7% | 20 | 17 (85.0%) | 18 | 149.8 ± 6.2 | 75,231 ± 3,784 |

---

## 4. Phương pháp đo thời gian & Ví dụ thực tế

Thời gian trên bảng là **wall-clock end-to-end**: bấm giờ từ lúc bắt đầu gọi `Orchestrator.run(...)` (hoặc Writer ở Baseline) đi qua toàn bộ các lời gọi LLM (`Composer`, `Solver`, `Reviewer`, vòng sửa `Targeted Loop`) cho đến khi biên dịch xong file `de_thi.pdf` bằng Tectonic (`tools/.local/tectonic/tectonic.exe`). Không gồm thời gian chuẩn bị test, chấm điểm hay sửa code.

- **Ví dụ Baseline (Seed 101 · `74.32s`):** `69.95s` sinh đề 1 lượt (API `69.70s` + parse/validate) + `4.38s` biên dịch PDF.
- **Ví dụ Parallel + Targeted Loop (Seed 303 · `153.72s`):** 3 Composer bắn song song tại `t=0s`, gối đầu Solver ngay khi P2/P3 xong → hết lượt 1 + Reviewer tại `132.86s` (dù tổng cộng dồn latency các call là ~256s; cộng `2.23s` PDF → `L0 = 135.09s`) → Targeted Loop sửa đúng `P1-3` hết `18.67s` (`10.4s` Writer + `8.1s` Solver độc lập) + `2.18s` biên dịch PDF cuối.
- **Ví dụ Sequence + Targeted Loop (Seed 303 · `268.06s`):** Composer chạy tuần tự từng phần nên hết lượt 1 tại `176.72s` (`L0 = 178.51s`, đúng `12/22`) → Targeted Loop sửa 10 câu P1 + đối chiếu lại P1/P2 hết `89.56s` → nâng lên `22/22` + `1.79s` PDF cuối.

---

## 5. Giới hạn minh bạch & Bước tiếp theo

1. **Tình trạng checkpoint seed 101:** Hai lượt seed 101 bản mới hoàn tất sau tiếp tục checkpoint (thời gian đã cộng phần chạy trước lần dừng); hai seed `202` và `303` chạy mới thành công ngay lần đầu (`100%` Format + PDF).
2. **Mở rộng Deterministic Code Gate:** Cả 2 lỗi duy nhất còn sót trên 132 câu cuối (`P1-1` ở Sequence seed 101 có hai phương án bằng nhau `66/3` và `22`; `P1-11` ở Parallel seed 303 thuộc lỗi `wrong_numeric_key_or_nonunique_options`) đều là ràng buộc tất định — cần kiểm tra bằng code ở cổng xác thực thay vì chỉ dựa vào prompt LLM.
3. **Phạm vi dữ liệu:** Bộ thử hiện tập trung vào toán nguyên hàm/tích phân có kiểm soát (chưa có hình ảnh/RAG thực tế); cần mở rộng sang ngân hàng đa chủ đề ở bước đánh giá tiếp theo.
4. **Truy xuất nguồn (local receipts ngoài Git):**
   - Historical 3 seeds: `D:\ASTRA-benchmarks\haiku-3seeds-20261129\verified_summary.json`
   - Seed 101 `v2`: `D:\ASTRA-benchmarks\haiku55-seed101-status-numeric-recovery-resumed-20261129\results.json`
   - Seeds 202 & 303 `v2`: `D:\ASTRA-benchmarks\haiku55-seeds202-303-measured-20261129\results.json`
