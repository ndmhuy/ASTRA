# Cross-check Part A

Compared `docs/slides/ASTRA-CT-part-a.md` with `ASTRA-CT-input-evidence.md`, `review-ct-lecturer.md`, `review-teacher.md`, `review-cold-read.md`, and `review-evidence.md`. Part A was not edited.

## Findings

### LOW — Slide 01 — Nested input types remain only partly formalized

**Exact phrase:** `khungDe: Record`; `taiLieu: List<TaiLieu>`; followed by “Khung đề giữ loại câu, số câu và thời lượng nếu đã chọn.”

**Correction suggestion:** Keep the explicit caveat that this is a conceptual model, not the application’s API. To make the formal specification fully checkable, either define the nested fields and types (for example, `khungDe: Optional<FormatSpec>` with typed parts and duration, and the fields of `TaiLieu`) or label those nested structures as intentionally unspecified. `TaiLieu` is currently named but not defined. This is a small completeness issue, not a claim that Part A uses the live API.

### MEDIUM — Slide 03 — “Đã đo luồng” could be mistaken for a proven application route

**Exact phrase:** `Dự kiến: 7 môn THPT + V-ACT. Đã đo luồng sinh–kiểm–sửa: nguyên hàm/tích phân THPT.`

**Correction suggestion:** Name this as the narrow N7 benchmark and state that it is a reported benchmark result, not proof that the main application route supports the single-question example or every listed format. Suggested wording: “Phạm vi dự kiến: 7 môn THPT + V-ACT. Benchmark N7 đã đo một họ bài nguyên hàm/tích phân; kết quả này không xác nhận mọi đường giao diện hay định dạng.” The following main-versus-MAS branch distinction is useful and should remain.

### PASS — Slides 01–02 — The single-question example is not presented as a real full run

**Exact phrases:** `TỰ TẠO, THU NHỎ MỘT CÂU`; `TỰ TẠO — KHÔNG PHẢI KẾT QUẢ CHẠY ỨNG DỤNG`; “ví dụ này chưa qua quy trình giải và rà soát của ASTRA”; “một câu không chứng minh luồng ấy hỗ trợ đề một câu hoặc đã xuất trọn gói.”

**Correction suggestion:** None. Keep these labels and caveats visible with the example. They correctly separate the checked arithmetic and conceptual input/output pair from a model-generated or end-to-end application run. The source review confirms the fixed main frame is 90 minutes/22 questions; the one-question sample does not establish support for a one-question run.

### PASS — Slide 03 — Intended file formats, source-inspected routes, and branch-only MAS are separated

**Exact phrases:** `ĐÃ ĐỐI CHIẾU MÃ NGUỒN`; `MÃ Ở NHÁNH RIÊNG, CHƯA PHẢI MAIN TẠI MỐC NÀY`; “Đây là danh mục của từng tài liệu/cấu hình, không phải kết quả nghiệm thu từng đường đọc hoặc xuất.”

**Correction suggestion:** None. The slide labels the 7-subject/V-ACT scope as intended, separates the source-inspected main route from branch-only MAS planning, and says the format list is not route acceptance. It also avoids importing Lecturing’s separate small-input policy or 10-image experiment as ASTRA product behavior, consistent with the intake evidence note and review boundary.
