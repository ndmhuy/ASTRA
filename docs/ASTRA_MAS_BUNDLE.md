# Backend lập kế hoạch MAS cho ASTRA

**Confidential · Self-developed.** The MAS component was developed privately
for Lecturing. The ASTRA handoff contains the compiled implementation, bundled
planning data and the integration contract. The MAS implementation source
remains private. Distribution is limited to ASTRA.

Gói nội bộ dành cho ASTRA. Backend đọc yêu cầu, ma trận và tài liệu tham khảo,
gửi prompt qua callback do ASTRA cấp, rồi trả toàn bộ kế hoạch MAS dưới dạng
dữ liệu tuần tự hóa được thành JSON. ASTRA tự chọn model và giữ thông tin xác
thực trong callback. Module chạy qua Python trên macOS và Windows.

## Cài và tích hợp

Giải nén ZIP nội bộ. Dùng CPython 3.11 trong môi trường ASTRA và chạy từ thư mục
vừa giải nén.

```sh
python -m pip install ./exam_baseline-0.1.0-cp311-none-any.whl -c requirements-tested.txt
```

Tích hợp tại điểm backend chọn, truyền một hàm async nhận `MasPrompt` và trả
văn bản JSON từ model. `MasPrompt` có `recipe`, `system`, `user` và `images`
(PNG bytes). Adapter LLM của ASTRA tự chuyển sang định dạng nhà cung cấp.

```python
from pathlib import Path

from exam_baseline.mas import MasFile, MasInput, MasLimits, MasPrompt, prepare_plan


async def complete(prompt: MasPrompt) -> str:
    return await astra_llm.complete_text(  # Thay bằng adapter LLM của ASTRA.
        system=prompt.system,
        user=prompt.user,
        images=prompt.images,
    )


matrix = Path("ma-tran.csv")
result = await prepare_plan(
    MasInput(
        exam_type="THPTQG",
        subject="Toán",
        grade=12,
        instruction="Chỉ dùng nội dung đạo hàm.",
        matrix=MasFile(filename=matrix.name, data=matrix.read_bytes()),
    ),
    complete,
    limits=MasLimits(max_file_bytes=4 * 1024**2, max_plan_bytes=2 * 1024**2),
)
```

`result["plan"]` là envelope MAS nguyên vẹn, gồm scope, inputs.shape, cells, revisions
và findings. Đọc thêm `result["state"]` và `result["gaps"]` để xử lý các trường
hợp còn thiếu bằng chứng. Khi ô còn thiếu chủ đề hoặc yêu cầu, trạng thái ngoài
là `blocked` và `gaps` ghi từng địa chỉ. Envelope MAS và revision vẫn được
giữ nguyên. Các lỗi đầu vào, callback và giới hạn kích thước có
`MasError.code`; vượt giới hạn đầu ra trả mã lỗi thay vì cắt JSON.

## Hợp đồng I/O

Điểm vào là `await prepare_plan(input: MasInput, complete: MasCompletion, *, limits: MasLimits | None = None) -> MasResult`.

### Đầu vào từ ASTRA

| Trường `MasInput` | Kiểu | Ý nghĩa |
| --- | --- | --- |
| `exam_type` | `str` | Mã định dạng trong registry MAS, ví dụ `THPTQG` |
| `subject` | `str` | Tên môn học, ví dụ `Toán` |
| `grade` | `int` | Lớp từ 1 đến 12 |
| `instruction` | `str` | Phạm vi và yêu cầu. Mặc định là chuỗi rỗng |
| `matrix` | `MasFile \| None` | Ma trận tùy chọn. Mặc định là `None` |
| `materials` | `tuple[MasFile, ...]` | Các tài liệu tham khảo. Mặc định là tuple rỗng |

`MasFile.filename` là tên tệp có phần mở rộng. `MasFile.data` là nội dung
`bytes` gốc. Nếu ASTRA nhận tải lên ở dạng Base64, giải mã trước khi gọi.
Ma trận có thể là một bảng CSV, XLSX hoặc DOCX đọc được bởi MAS. Đầu vào tham
khảo có thể là văn bản, tài liệu Office, PDF hoặc ảnh trong các định dạng mà
bộ chuyển đổi MAS hỗ trợ.

### I/O của callback LLM

| Trường `MasPrompt` | Kiểu | Ý nghĩa |
| --- | --- | --- |
| `recipe` | `str` | Tên tác vụ MAS để ASTRA theo dõi hoặc chọn model |
| `system` | `str` | Chỉ dẫn của tác vụ |
| `user` | `str` | Payload dữ liệu đã được MAS đóng khung |
| `images` | `tuple[bytes, ...]` | Ảnh PNG theo thứ tự prompt, hoặc tuple rỗng |

`MasCompletion = Callable[[MasPrompt], Awaitable[str]]`. Trả nguyên văn JSON
do model sinh theo schema trong prompt. Một kế hoạch có thể phát sinh nhiều
lượt gọi, chẳng hạn đọc ảnh, tóm tắt nguồn, xác định phạm vi và lập các phần.

### Đầu ra về ASTRA

| Trường `MasResult` | Kiểu | Ý nghĩa |
| --- | --- | --- |
| `schema_version` | `"astra-mas-plan-v1"` | Phiên bản hợp đồng của gói |
| `state` | `"ready" \| "blocked"` | `ready` khi đủ các ô dự kiến, `blocked` khi còn thiếu nội dung hoặc nguồn cần thiết |
| `plan` | `dict` | Toàn bộ envelope MAS v2 với `inputs.shape`, `scope`, `cells`, `groups`, `delivery` và revision |
| `gaps` | `list[dict]` | Cảnh báo của MAS, cùng mã `mas_unfilled_cells` và địa chỉ khi còn ô thiếu nội dung |

Mỗi ô có địa chỉ `(part_id, idx, sub)`. Dùng `plan.plan_revision` để gắn kết
quả với đúng phiên bản. Khi cần lưu dạng chuỗi, dùng
`json.dumps(result, ensure_ascii=False)`.

### Lỗi có kiểu

- Đầu vào hoặc giới hạn nguồn: `mas_file_count_limit`, `mas_file_bytes_limit`,
  `mas_total_bytes_limit`, `mas_instruction_limit` và mã `small_input_*` từ MAS.
- Callback: `mas_llm_failed` hoặc `mas_llm_reply_invalid`.
- Kích thước và thời gian: `mas_prompt_chars_limit`, `mas_reply_chars_limit`,
  `mas_plan_bytes_limit`, `mas_timeout`.
- Cài đặt và tiến trình: `mas_bundle_missing`, `mas_bundle_invalid`,
  `mas_python_version_mismatch`, `mas_runtime_failed`, `mas_protocol_error`.

## Giới hạn theo lượt

| Cấu hình | Mặc định | Đơn vị |
| --- | ---: | --- |
| `max_files`, `max_pages`, `max_images` | 10 mỗi loại | Số lượng |
| `max_file_bytes`, `max_total_bytes` | 8 MiB, 16 MiB | Byte |
| `max_source_chars`, `max_total_source_chars` | 30.000, 60.000 | Ký tự |
| `max_instruction_chars` | 20.000 | Ký tự |
| `max_prompt_chars` | 200.000 | Ký tự system + user mỗi lượt gọi |
| `max_reply_chars` | 400.000 | Ký tự phản hồi mỗi lượt gọi |
| `max_plan_bytes` | 4 MiB | Byte UTF-8 của kết quả JSON |
| `max_run_seconds` | 600 | Giây |

Các giới hạn nguồn chỉnh được trong phạm vi bộ đọc MAS hiện hành, với giá trị
mặc định ở mức trần của bộ đọc. PDF dùng Poppler trên PATH. Đọc công thức Word
và phục hồi định dạng cũ có thể dùng Pandoc.

## Build nội bộ từ hai repo

Trong checkout ASTRA có thư mục build sạch, dùng Python 3.11 với gói `build`.

```sh
python tools/build_mas_bundle.py /path/to/Lecturing_Source
python -m pytest -q tests/test_mas_bundle.py
python -m build --wheel -C--build-option=--python-tag=cp311
```

Wheel chứa bytecode MAS, prompt lập kế hoạch, bản đồ chương trình, thang mức
độ và các exam profile từ commit Lecturing
`4cd3a7dc59329aa9f640bbd213b26859506de1bf`. Gói cài dùng artifact tại runtime.
Snapshot dùng bản app main đã fetch, gồm các pack gần nhất đã tích hợp từ các
phiên dữ liệu 25/11 và pack Toán trùng bản được đối chiếu trong handoff 26/11.
Dữ liệu đóng gói gồm 36 tệp bản đồ chương trình, 6 tệp thang mức độ và 19 exam
profile. Tệp `DATA-MANIFEST.json` ghi SHA-256 từng tệp để nhận diện bản dữ liệu. Bytecode và
dữ liệu có thể được trích xuất. Phạm vi chia sẻ là ASTRA nội bộ.

## Đặc tả luồng ingest

Dùng nguyên **Sơ đồ quyết định cho input và ma trận** ở mục 6 của
`docs/plans/LANES-2026-11-21-what-and-why.md` trong Lecturing, pin tại commit
`4cd3a7dc59329aa9f640bbd213b26859506de1bf`. Sơ đồ là đặc tả để trình bày cách
phân nhánh đề mẫu, ma trận, tài liệu hoặc yêu cầu chỉ có lời, rồi xử lý phạm vi,
cấu trúc và nguồn của từng ô. Hợp đồng I/O ở trên mô tả điểm nối ASTRA dùng
thực tế.

Bản gốc vẽ cả các thao tác trong Lecturing. Với ASTRA, bên gọi truyền vai tệp
qua `matrix` và `materials`, cấp callback LLM và nhận kế hoạch JSON. Các nút
chọn, xác nhận hoặc ghi paper nằm trong sơ đồ để giữ ngữ cảnh của luồng gốc.

- `ASTRA_MAS_INGEST_FLOW.mmd` giữ nguyên sơ đồ Mermaid gốc.
- `ASTRA_MAS_INGEST_SPEC.pdf` là bản đặc tả đã render.
- `ASTRA_MAS_INGEST_SPEC.tex` là bản trình bày LaTeX, dùng hình vector
  `ASTRA_MAS_INGEST_CHART.pdf`. Có thể biên dịch bằng
  `xelatex ASTRA_MAS_INGEST_SPEC.tex` trong thư mục đã giải nén.
