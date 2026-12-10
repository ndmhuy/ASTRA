# MAS Planner trong luồng tạo đề THPT

Tài liệu dành cho người tích hợp chatbot, UI và pipeline ASTRA. Hợp đồng gốc của
runtime là [ASTRA MAS I/O](../mas/ASTRA_MAS_IO_CONTRACT.md).

## Đối chiếu adapter và kết quả runtime

Trên main, Toán dùng bộ lập kế hoạch theo prompt và RAG của ASTRA. Nhánh
`feat/longlth2297/assistant-mas-handoff` (`abacc12`) thêm cuộc gọi bundle MAS cho
THPT. Adapter ở commit đó ghép topic và requirement của các ý P2 vào slot,
dùng level để dựng ma trận, lưu revision và một phần cảnh báo, rồi bỏ các
trường context khác.

| Trường MAS | Adapter tại `abacc12` | Tích hợp này |
| --- | --- | --- |
| `schema_version`, `state`, `plan.version` | Kiểm tra envelope ngoài, dừng nếu blocked | Dùng `astra-mas-plan-v1` và plan v2. Trạng thái ngoài quyết định blocked. Giữ bản ứng viên để truy vết. |
| `gaps` | Giữ mã | Giữ nguyên chi tiết, kể cả địa chỉ và ID nguồn. Gộp cảnh báo khác nhau từ envelope, scope, delivery và intake report. Một cảnh báo blocking của riêng delivery vẫn có thể đi cùng plan ready. |
| `plan_revision` và các revision liên quan | Lưu chuỗi revision | Kiểm tra định dạng, đối chiếu liên kết revision khi có. Lưu SHA-256 của MAS result, cấu hình job và native request đã ánh xạ. |
| `inputs.shape` | Bỏ qua | Đối chiếu phần, số câu, dạng câu, bề rộng ô và bố cục nhóm Tiếng Anh khi có. ASTRA áp dụng template và thời lượng cố định. |
| `cells` | Ánh xạ topic, requirement và level. Các ý P2 dùng chuỗi tổng hợp. | Giữ các trường slot cho luồng soạn và RAG hiện có. Context giữ nguyên từng ô theo câu và ý a–d, gồm assessment, source, provenance, file_value và trường tùy chọn nếu có. |
| `scope`, `part_notes`, `groups`, `disclosures` | Bỏ qua | Đưa phạm vi, ghi chú và ngữ liệu nhóm đến bước soạn và kiểm tra. Composer nhận nhóm có giao với các câu trong batch. |
| `inputs.materials`, `delivery`, `intake_report` | Bỏ qua | Giữ ID, hash, tóm tắt và bằng chứng đính kèm địa chỉ. Delivery thực tế có `allocations`, `delivery` và `by_part`; mục theo phần có `summary`, `topics`, `source_hash` và `addresses`. Bản audit đầy đủ lưu các claim đề xuất chỉ chứa hash. Prompt giữ claim có nguồn hoặc nội dung bổ sung. |

Scope, nguồn, nhận xét và các trường tùy chọn có thể vắng mặt hoặc rỗng.
Địa chỉ ô MAS là `(part_id, idx, sub)`. Câu thường có `sub: null`, P2 có
bốn ý riêng. Math RAG tiếp tục kiểm tra phạm vi và bằng chứng của native slot.

## Hợp đồng với chatbot và UI

Trong hộp thoại tạo đề theo mẫu, chọn mẫu THPT rồi bấm **Tạo đề thi** để chạy
luồng chuẩn, gồm bước Blind Solver. Nút **Thử tạo lại** cũng dùng luồng chuẩn
khi tạo yêu cầu mới từ một lần chạy cũ. Tích hợp gọi API có thể yêu cầu lập kế
hoạch MAS bằng tham số bên dưới.

- Gửi yêu cầu đã xác nhận qua `POST /api/exams/generate?prepare_with_mas=true`.
  Giữ generation body, `Idempotency-Key`, workspace và các ID `uploadedFiles`.
  Backend lưu loại của từng tệp đính kèm khi xếp hàng, ưu tiên vai trò trong
  `inputSpec.documents`. Resume và retry giữ vai trò đã lưu kể cả khi metadata
  của tệp được sửa sau đó. MAS kiểm SHA-256 của tệp gốc và nhận một ma trận
  CSV, DOCX hoặc XLSX.
  Với ma trận PDF, dùng luồng tạo đề tiêu chuẩn không bật cờ MAS. Tệp tải bằng
  bản cũ cần được đính kèm lại nếu thiếu bản gốc. Dùng cờ này cho preset THPT có model.
- Lấy `GET /api/exams/{jobId}/status` hoặc luồng events. Sau lập kế hoạch có
  `masPlan.{state,revision,gaps}`. Hiển thị chi tiết cảnh báo ready khi người dùng
  cần kiểm tra đề. Nếu job failed, dùng `error.code`, `message` và `details`.
  `mas_plan_blocked` yêu cầu bổ sung những mục nêu trong `details.gaps`.
  `mas_plan_incompatible` báo khung hoặc dữ liệu xung đột. Người dùng sửa đầu
  vào rồi xác nhận job mới.
- SQLite lưu nguyên JSON MAS result trong `mas_results` theo `jobId`. Một
  giao dịch khóa quyền thực thi cập nhật kết quả, receipt và native request.
  Giới hạn mặc định của runtime cho result là 4 MiB. Resume/retry cùng job kiểm
  tra ID, revision và fingerprint trước khi dùng bản đã lưu. Lượt tạm dừng
  trước khi MAS trả kết quả hoàn chỉnh sẽ lập lại plan khi tiếp tục.

## Context gửi model và giới hạn

ASTRA gửi `mas_context` trong JSON user message của Composer, lượt sửa Composer
và Reviewer. Composer nhận các ô, nhóm và allocation liên quan đến batch hoặc
câu cần sửa. Reviewer nhận toàn bộ context đã giới hạn. System message cố định
quy định độ ưu tiên của template, lược đồ và quy tắc môn học. Tài liệu và bằng
chứng là dữ liệu tham khảo. Blind Solver tiếp tục giải từ nội dung đề học sinh.

Tiếng Anh dùng bố cục nhóm hiện có. Hướng dẫn nhóm khác được giữ theo các câu
liên quan và đi kèm `mas_groups_context_only` khi ASTRA không có cấu trúc đó.
Context có giới hạn 65.536 byte UTF-8. Vượt giới hạn trả `mas_context_limit`
kèm kích thước và giữ result gốc. Giáo viên vẫn cần kiểm tra chất lượng câu hỏi
và độ bao phủ trước khi duyệt đề.

## Kiểm chứng

- Bundle MAS thật với CSV tổng hợp và callback giả lập trả ready cho cả bảy
  preset. Toán trả 34 ô, mỗi môn còn lại trả 40 ô. Nhóm Tiếng Anh khớp bố cục
  ASTRA. Vật lí, Hóa học và Sinh học trả các nhóm dùng chung ngữ liệu.
- Smoke API trên `dda6666` kết hợp bundle thật với ma trận đạo hàm CSV, ghi chú
  TXT tổng hợp, RAG fixture và model giả lập. Job completed sau 8 callback
  MAS, 3 lượt Composer, 1 Reviewer và 5 lượt Blind Solver. Request Composer
  giữ tóm tắt và SHA-256 của nguồn gắn tại P1-1. Job giữ 66 cảnh báo có địa chỉ.
- Kiểm tra riêng adapter HTTP Chat Completions bằng MockTransport xác nhận
  bốn ô a–d của P2-1 và assessment có trong JSON user message. Lượt smoke dùng
  dữ liệu tổng hợp, không phát sinh inference trả phí.
