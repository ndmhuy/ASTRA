"""Regression tests for ExamInputSpec, matrix parsing, roles, budgets, and adjacent uploads."""

import json
from io import BytesIO
from uuid import uuid4

from docx import Document
from fastapi.testclient import TestClient
from reportlab.pdfgen.canvas import Canvas

from exam_baseline.api.app import create_app
from exam_baseline.config import Settings
from exam_baseline.thpt.agents import ComposerAgent
from exam_baseline.thpt.models import Request as ThptRequest
from exam_baseline.thpt.subject_workflow import SubjectComposer
from exam_baseline.thpt.subjects import subject_request
from exam_baseline.ui.input_documents import POLICY, _pdf_quality_warnings, reference_material
from exam_baseline.ui.matrix_parser import parse_matrix_document
from tests.api.test_adjacent_web_search import _ScriptedAdjacentProvider
from tests.api.test_ui_jobs import PAYLOAD, fixture_app, wait


def _chemistry_payload(**overrides):
    return {
        "formatId": "thpt-chemistry",
        "formatVersion": "1",
        "subject": "Hóa Học",
        "grade": 12,
        "examType": "THPT_STANDARD",
        "durationMinutes": 50,
        "itemCount": 28,
        "prompt": "Soạn đề Hóa Học THPT.",
        **overrides,
    }


def _csv_math_matrix() -> bytes:
    rows = ["part,topic,level,count"]
    rows.append("P1,Hàm số,NB,4")
    rows.append("P1,Tích phân,TH,4")
    rows.append("P1,Xác suất,VD,4")
    rows.append("P2,Hàm số,TH,2")
    rows.append("P2,Hình học không gian,VD,2")
    rows.append("P3,Tích phân,VD,3")
    rows.append("P3,Xác suất,VDC,3")
    return "\n".join(rows).encode("utf-8")


def _docx_pipe_table(rows: list[tuple[str, ...]]) -> bytes:
    buf = BytesIO()
    doc = Document()
    doc.add_paragraph("Ma trận đề thi")
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    for r_idx, row in enumerate(rows):
        for c_idx, cell in enumerate(row):
            table.cell(r_idx, c_idx).text = cell
    doc.save(buf)
    return buf.getvalue()


def test_structured_input_spec_allocates_subject_topics_and_difficulty(tmp_path):
    app, _ = fixture_app(tmp_path)
    with TestClient(app) as client:
        evaluated = client.post(
            "/api/exam-formats/evaluate",
            json=_chemistry_payload(
                inputSpec={
                    "schemaVersion": "exam-input-spec-v1",
                    "topics": ["Ester và lipid"],
                    "difficulty": "Tăng câu vận dụng cao",
                    "requirements": ["Tránh câu tính toán rườm rà"],
                }
            ),
        )
        assert evaluated.status_code == 200, evaluated.text
        request_data = evaluated.json()["request"]
        slots = request_data["slots"]
        assert len(slots) == 28
        assert all(slot["topic"] == "Ester và lipid" for slot in slots)
        advanced_levels = [slot["level"] for slot in slots if slot["level"] in {"VD", "VDC"}]
        assert len(advanced_levels) >= 12
        assert "Tránh câu tính toán rườm rà" in request_data["requirements"]


def test_structured_input_spec_routes_thpt_math_without_chuyen_de_prefix(tmp_path, monkeypatch):
    captured: dict[str, object] = {}
    base_slots = parse_matrix_document(
        _csv_math_matrix().decode("utf-8"), "matrix.csv", {"P1": 12, "P2": 4, "P3": 6}
    ).slots
    assert base_slots is not None

    def fake_plan_request(prompt: str, **kwargs):
        captured["prompt"] = prompt
        captured["kwargs"] = kwargs
        return ThptRequest(
            slots=[s.model_copy(update={"topic": "Xác suất"}) for s in base_slots],
            requirements=["Ưu tiên bài toán thực tế"],
        )

    monkeypatch.setattr("exam_baseline.ui.jobs.plan_request_from_prompt", fake_plan_request)
    app, _ = fixture_app(tmp_path)
    with TestClient(app) as client:
        evaluated = client.post(
            "/api/exam-formats/evaluate",
            json={
                **PAYLOAD,
                "prompt": "Soạn đề kiểm tra Toán 12",
                "inputSpec": {
                    "schemaVersion": "exam-input-spec-v1",
                    "topics": ["Xác suất"],
                    "difficulty": "Tăng câu vận dụng",
                    "requirements": ["Ưu tiên bài toán thực tế"],
                },
            },
        )
        assert evaluated.status_code == 200, evaluated.text
        assert "Xác suất" in str(captured["prompt"])
        assert "Tăng câu vận dụng" in str(captured["prompt"])
        request_data = evaluated.json()["request"]
        assert len(request_data["slots"]) == 22
        assert any("Xác suất" in slot["topic"] for slot in request_data["slots"])
        assert "Ưu tiên bài toán thực tế" in request_data["requirements"]


def test_matrix_parser_handles_csv_json_docx_mismatch_and_freeform():
    math_counts = {"P1": 12, "P2": 4, "P3": 6}
    physics_counts = {"P1": 18, "P2": 4, "P3": 6}

    csv_text = _csv_math_matrix().decode("utf-8")
    parsed_csv = parse_matrix_document(csv_text, "matrix.csv", math_counts)
    assert parsed_csv.applied_structured is True
    assert parsed_csv.slots is not None and len(parsed_csv.slots) == 22
    assert parsed_csv.warnings == []
    assert parsed_csv.slots[0].id == "P1-1" and parsed_csv.slots[0].topic == "Hàm số"
    assert parsed_csv.slots[-1].id == "P3-6" and parsed_csv.slots[-1].level == "VDC"

    json_payload = json.dumps(
        {
            "rows": [
                {"part": "P1", "topic": "Hàm số", "level": "NB", "count": 12},
                {"part": "P2", "topic": "Tích phân", "level": "TH", "count": 4},
                {"part": "P3", "topic": "Xác suất", "level": "VD", "count": 6},
            ]
        },
        ensure_ascii=False,
    )
    parsed_json = parse_matrix_document(json_payload, "matrix.json", math_counts)
    assert parsed_json.applied_structured is True
    assert parsed_json.slots is not None and len(parsed_json.slots) == 22

    pipe_text = "\n".join(
        [
            "Phần | Chủ đề | Mức độ | Số câu",
            "P1 | Động lực học | NB | 18",
            "P2 | Vật lý nhiệt | TH | 4",
            "P3 | Từ trường | VD | 6",
        ]
    )
    parsed_pipe = parse_matrix_document(pipe_text, "matrix.docx", physics_counts)
    assert parsed_pipe.applied_structured is True
    assert parsed_pipe.slots is not None and len(parsed_pipe.slots) == 28

    mismatched = parse_matrix_document(
        "part,topic,level,count\nP1,Hàm số,NB,5\n", "short.csv", math_counts
    )
    assert mismatched.applied_structured is False
    assert mismatched.slots is None
    assert "Hàm số" in mismatched.topics
    assert any(w["code"] == "matrix_count_mismatch" for w in mismatched.warnings)

    freeform = parse_matrix_document(
        "Chuyên đề: Dao động cơ, Sóng cơ\nTăng câu vận dụng", "notes.txt", physics_counts
    )
    assert freeform.applied_structured is False
    assert freeform.slots is None
    assert freeform.topics == ["Dao động cơ", "Sóng cơ"]
    assert any(w["code"] == "matrix_freeform_fallback" for w in freeform.warnings)


def test_matrix_upload_patch_kind_and_evaluate_integration(tmp_path):
    app, _ = fixture_app(tmp_path)
    with TestClient(app) as client:
        uploaded = client.post(
            "/api/input-documents",
            params={"filename": "matrix.csv", "kind": "supplementary"},
            content=_csv_math_matrix(),
        )
        assert uploaded.status_code == 201, uploaded.text
        doc_id = uploaded.json()["id"]
        assert uploaded.json()["kind"] == "supplementary"

        # PATCH kind to matrix persists and validates invalid/unknown IDs cleanly.
        patched = client.patch(f"/api/input-documents/{doc_id}", json={"kind": "matrix"})
        assert patched.status_code == 200, patched.text
        assert patched.json()["kind"] == "matrix"
        assert (
            client.patch("/api/input-documents/not-a-uuid", json={"kind": "matrix"}).status_code
            == 422
        )
        assert (
            client.patch(f"/api/input-documents/{uuid4()}", json={"kind": "matrix"}).status_code
            == 404
        )

        # Exact matrix applies structured slots and trims raw matrix reference body to summary cap.
        evaluated = client.post(
            "/api/exam-formats/evaluate",
            json={**PAYLOAD, "uploadedFiles": [doc_id]},
        )
        assert evaluated.status_code == 200, evaluated.text
        data = evaluated.json()
        assert data["inputWarnings"] == []
        assert data["request"]["slots"][0]["topic"] == "Hàm số"
        assert data["request"]["slots"][4]["topic"] == "Tích phân"
        assert data["request"]["slots"][-1]["level"] == "VDC"

        # Mismatched matrix surfaces inputWarnings and propagates extracted topics.
        mismatch_doc = client.post(
            "/api/input-documents",
            params={"filename": "bad-matrix.csv", "kind": "supplementary"},
            content=b"part,topic,level,count\nP1,Ester va lipid,TH,5\n",
        ).json()
        evaluated_override = client.post(
            "/api/exam-formats/evaluate",
            json=_chemistry_payload(
                uploadedFiles=[mismatch_doc["id"]],
                inputSpec={
                    "schemaVersion": "exam-input-spec-v1",
                    "documents": [{"id": mismatch_doc["id"], "kind": "matrix"}],
                },
            ),
        )
        assert evaluated_override.status_code == 200, evaluated_override.text
        override_body = evaluated_override.json()
        assert any(w["code"] == "matrix_count_mismatch" for w in override_body["inputWarnings"])
        assert all(slot["topic"] == "Ester và lipid" for slot in override_body["request"]["slots"])


def test_adjacent_exam_uploads_reach_composer_and_never_reach_solver(tmp_path):
    providers = {
        role: _ScriptedAdjacentProvider(role)
        for role in ("composer", "illustrator", "solver", "reviewer")
    }
    app = create_app(
        Settings.for_offline().model_copy(update={"latex_cache_dir": tmp_path / "_tex-cache"}),
        pipeline_providers=providers,
        ui_output_root=tmp_path,
    )
    with TestClient(app) as client:
        doc = client.post(
            "/api/input-documents",
            params={"filename": "ielts-notes.txt", "kind": "supplementary"},
            content=b"PRIVATE_UPLOAD_ADJACENT: Focus on academic reading coherence.",
        ).json()
        started = client.post(
            "/api/exams/generate",
            headers={"Idempotency-Key": "adj-upload-1"},
            json={
                "formatId": "adjacent-ielts",
                "formatVersion": "1",
                "adjacentTopicId": "ielts",
                "subject": "IELTS",
                "grade": 12,
                "examType": "CUSTOM",
                "durationMinutes": 20,
                "itemCount": 4,
                "prompt": "Soạn đề IELTS Academic 4 câu",
                "uploadedFiles": [doc["id"]],
            },
        )
        assert started.status_code == 202, started.text
        job_id = started.json()["jobId"]
        assert wait(client, job_id)["status"] == "completed"
        composer_refs = "\n".join(providers["composer"].calls[0]["reference_material"])
        assert "PRIVATE_UPLOAD_ADJACENT" in composer_refs
        assert "PRIVATE_UPLOAD_ADJACENT" not in json.dumps(providers["solver"].calls)
        assert "UNTRUSTED_USER_DOCUMENT" not in json.dumps(providers["solver"].calls)


def test_reference_budget_section_splitting_pipe_table_and_pdf_warning(tmp_path):
    app, _ = fixture_app(tmp_path)
    with TestClient(app) as client:
        # 1. Multi-row DOCX keeps pipes in preview, but strips pipes in Composer reference_material.
        docx_bytes = _docx_pipe_table(
            [("Chủ đề", "Mức độ"), ("Đạo hàm", "Thông hiểu"), ("Tích phân", "Vận dụng")]
        )
        docx_doc = client.post(
            "/api/input-documents",
            params={"filename": "table.docx", "kind": "supplementary"},
            content=docx_bytes,
        ).json()
        assert "Đạo hàm | Thông hiểu" in docx_doc["preview"]
        docx_refs = reference_material(tmp_path, [docx_doc["id"]])
        assert "Hàng 1: Chủ đề; Mức độ" in docx_refs[0]
        assert "Đạo hàm | Thông hiểu" not in docx_refs[0]

        # 2. Large 3-part sample_exam splits into [THPT_PART:P1/P2/P3] and filters per batch.
        sample_text = (
            "PHẦN I. Câu trắc nghiệm nhiều phương án lựa chọn.\n"
            + ("P1_UNIQUE_SAMPLE nội dung mẫu phần 1. " * 140)
            + "\n\nPHẦN II. Câu trắc nghiệm đúng sai.\n"
            + ("P2_UNIQUE_SAMPLE nội dung mẫu phần 2. " * 140)
            + "\n\nPHẦN III. Câu trắc nghiệm trả lời ngắn.\n"
            + ("P3_UNIQUE_SAMPLE nội dung mẫu phần 3. " * 140)
        )
        sample_doc = client.post(
            "/api/input-documents",
            params={"filename": "sample.txt", "kind": "sample_exam"},
            content=sample_text.encode("utf-8"),
        ).json()
        split_refs = reference_material(tmp_path, [sample_doc["id"]])
        assert len(split_refs) == 3
        assert any(ref.startswith("[THPT_PART:P1]") for ref in split_refs)
        assert any(ref.startswith("[THPT_PART:P2]") for ref in split_refs)
        assert any(ref.startswith("[THPT_PART:P3]") for ref in split_refs)

        math_slots = parse_matrix_document(
            _csv_math_matrix().decode("utf-8"), "matrix.csv", {"P1": 12, "P2": 4, "P3": 6}
        ).slots
        assert math_slots is not None
        math_req = ThptRequest(slots=math_slots, reference_material=split_refs)
        p1_data = ComposerAgent().data(math_req, "P1", "", None)
        assert len(p1_data["reference_material"]) == 1
        assert "P1_UNIQUE_SAMPLE" in p1_data["reference_material"][0]
        assert "P2_UNIQUE_SAMPLE" not in "\n".join(p1_data["reference_material"])

        subj_req = subject_request("thpt-chemistry", "Hóa 12")
        subj_req.reference_material = split_refs
        p2_data = SubjectComposer().data(subj_req, "P2_1", "", None)
        assert len(p2_data["reference_material"]) == 1
        assert "P2_UNIQUE_SAMPLE" in p2_data["reference_material"][0]
        assert "P1_UNIQUE_SAMPLE" not in "\n".join(p2_data["reference_material"])

        # 3. Multi-file supplementary prioritizes matching topic paragraphs within prompt budget.
        filler_para = "Nội dung không liên quan về lịch sử cổ đại. " * 60
        target_para = "Chuyên đề Ester và lipid phản ứng xà phòng hóa đặc trưng. " * 10
        doc1_text = "\n\n".join([filler_para] * 6)
        doc2_text = "\n\n".join([filler_para] * 5 + [target_para])
        assert len(doc1_text) <= POLICY["max_characters"]
        assert len(doc2_text) <= POLICY["max_characters"]
        assert len(doc1_text) + len(doc2_text) > POLICY["max_total_prompt_characters"]
        supp_doc_1 = client.post(
            "/api/input-documents",
            params={"filename": "book-1.txt", "kind": "supplementary"},
            content=doc1_text.encode("utf-8"),
        )
        supp_doc_2 = client.post(
            "/api/input-documents",
            params={"filename": "book-2.txt", "kind": "supplementary"},
            content=doc2_text.encode("utf-8"),
        )
        assert supp_doc_1.status_code == 201 and supp_doc_2.status_code == 201
        budgeted = reference_material(
            tmp_path,
            [supp_doc_1.json()["id"], supp_doc_2.json()["id"]],
            topic_hints=["Ester và lipid"],
        )
        combined_budgeted = "\n".join(budgeted)
        assert "Ester và lipid" in combined_budgeted
        assert len(combined_budgeted) <= POLICY["max_total_prompt_characters"] + 2400

        # 4. Garbled PDF text triggers pdf_low_text_quality warning.
        assert _pdf_quality_warnings("math.pdf", "Câu 1: " + "\ufffd" * 20) == [
            "pdf_low_text_quality"
        ]
        assert _pdf_quality_warnings("clean.pdf", "Câu 1: Hàm số đồng biến trên R") == []
        assert _pdf_quality_warnings("notes.txt", "\ufffd" * 20) == []


def _vietnamese_matrix_pdf() -> bytes:
    """Build a synthetic 1-page PDF mirroring a 22-question THPT Math matrix table."""
    buf = BytesIO()
    c = Canvas(buf, pagesize=(600, 840))
    y = 800
    c.drawString(120, y, "MA TRAN DE THI TOT NGHIEP THPT QUOC GIA NAM 2026")
    y -= 28
    c.drawString(30, y, "STT")
    c.drawString(65, y, "LOP")
    c.drawString(110, y, "CHU DE")
    c.drawString(370, y, "Nhan biet -")
    c.drawString(470, y, "Van dung -")
    y -= 14
    c.drawString(370, y, "Thong hieu")
    c.drawString(470, y, "Van dung cao")
    rows = [
        ("SECTION", "Phan I. Cau trac nghiem nhieu phuong an lua chon"),
        ("1", "10", "He phuong trinh - Mien nghiem", "1", ""),
        ("2", "11", "Cap so cong - Cap so nhan", "2", ""),
        ("3", "11", "Thong ke", "1", ""),
        ("4", "11", "Mu - Logarit", "1", ""),
        ("5", "11", "Xac suat", "1", ""),
        ("6", "12", "Ham so", "2", ""),
        ("7", "12", "Toa do Oxyz", "2", ""),
        ("8", "12", "Nguyen ham - Tich phan", "2", ""),
        ("SECTION", "Phan II. Cau trac nghiem dung - sai"),
        ("9", "12", "Ham so", "1", ""),
        ("10", "12", "Toa do Oxyz", "", "1"),
        ("11", "12", "Nguyen ham - Tich phan", "", "1"),
        ("12", "12", "Xac suat co dieu kien", "", "1"),
        ("SECTION", "Phan III. Cau trac nghiem tra loi ngan"),
        ("13", "10", "He phuong trinh", "1", ""),
        ("14", "11", "Hinh hoc khong gian", "1", ""),
        ("15", "11", "Xac suat co dien", "", "2"),
        ("16", "12", "Ham so", "", "1"),
        ("17", "12", "Nguyen ham - Tich phan", "", "1"),
    ]
    for item in rows:
        y -= 20
        if item[0] == "SECTION":
            c.drawString(30, y, item[1])
        else:
            stt, grade, topic, basic, adv = item
            c.drawString(30, y, stt)
            c.drawString(65, y, grade)
            c.drawString(110, y, topic)
            if basic:
                c.drawString(395, y, basic)
            if adv:
                c.drawString(495, y, adv)
    y -= 24
    c.drawString(300, y, "Tong")
    c.drawString(395, y, "15")
    c.drawString(495, y, "7")
    c.save()
    return buf.getvalue()


def test_vietnamese_pdf_matrix_preserves_columns_and_allocates_exact_22_slots(tmp_path):
    app, _ = fixture_app(tmp_path)
    with TestClient(app) as client:
        # Even if uploaded as supplementary, matrix table header + exact 22 slots auto-applies.
        uploaded = client.post(
            "/api/input-documents",
            params={"filename": "Ma_tran_Toan_THPT_2026_Text.pdf", "kind": "supplementary"},
            content=_vietnamese_matrix_pdf(),
        )
        assert uploaded.status_code == 201, uploaded.text
        doc_id = uploaded.json()["id"]

        evaluated = client.post(
            "/api/exam-formats/evaluate",
            json={**PAYLOAD, "uploadedFiles": [doc_id]},
        )
        assert evaluated.status_code == 200, evaluated.text
        body = evaluated.json()
        slots = body["request"]["slots"]
        assert len(slots) == 22
        assert [warning["code"] for warning in body["inputWarnings"]] == ["matrix_grouped_levels"]

        # P1: 12 slots in exact PDF matrix order and NB/TH levels.
        p1 = [s for s in slots if s["part"] == "P1"]
        assert p1[0]["topic"] == "He phuong trinh - Mien nghiem"
        assert "Lớp 10" in p1[0]["objective"]
        assert [s["topic"] for s in p1[1:3]] == [
            "Cap so cong - Cap so nhan",
            "Cap so cong - Cap so nhan",
        ]
        assert p1[3]["topic"] == "Thong ke"
        assert p1[4]["topic"] == "Mu - Logarit"
        assert p1[5]["topic"] == "Xac suat"
        assert all(s["level"] in {"NB", "TH"} for s in p1)

        # P2: P2-1 is NB-TH (TH), while P2-2..4 are VD-VDC (VD with VD/VDC statements).
        p2 = [s for s in slots if s["part"] == "P2"]
        assert [s["topic"] for s in p2] == [
            "Ham so",
            "Toa do Oxyz",
            "Nguyen ham - Tich phan",
            "Xac suat co dieu kien",
        ]
        assert p2[0]["level"] == "TH"
        assert [s["level"] for s in p2[1:]] == ["VD", "VD", "VD"]
        assert p2[1]["statement_levels"] == ["NB", "TH", "VD", "VDC"]

        # P3: 2 NB-TH + 4 VD-VDC in exact order (2 Xac suat co dien, 0 Oxyz).
        p3 = [s for s in slots if s["part"] == "P3"]
        assert [s["topic"] for s in p3] == [
            "He phuong trinh",
            "Hinh hoc khong gian",
            "Xac suat co dien",
            "Xac suat co dien",
            "Ham so",
            "Nguyen ham - Tich phan",
        ]
        assert [s["level"] for s in p3[:2]] == ["TH", "TH"]
        assert all(s["level"] in {"VD", "VDC"} for s in p3[2:])

    # Unparseable matrix text always emits an honest matrix_unparsed warning (never silent).
    unparsed = parse_matrix_document("Just some random prose", "weird.txt", {"P1": 12})
    assert unparsed.applied_structured is False
    assert any(w["code"] == "matrix_unparsed" for w in unparsed.warnings)


def test_pdf_matrix_with_horizontal_parts_preserves_question_and_statement_counts(tmp_path):
    buffer = BytesIO()
    pdf = Canvas(buffer, pagesize=(850, 600))
    columns = range(260, 710, 50)
    pdf.drawString(30, 560, "MA TRAN KIEM TRA VAT LI")
    for x, label in (
        (30, "STT"),
        (80, "Don vi kien thuc"),
        (310, "PHAN I"),
        (460, "PHAN II"),
        (610, "PHAN III"),
    ):
        pdf.drawString(x, 530, label)
    for x, label in zip(columns, ("Biet", "Hieu", "Van") * 3, strict=True):
        pdf.drawCentredString(x, 505, label)
    pdf.drawString(704, 505, "TN")
    allocations = (
        ("Am hoc", (4, 2, 1, 2, 1, 1, 1, 0, 0)),
        ("Quang hoc", (2, 2, 0, 1, 1, 2, 0, 2, 0)),
        ("Dien hoc", (2, 1, 1, 1, 1, 2, 0, 0, 2)),
        ("Co hoc", (1, 1, 1, 2, 1, 1, 0, 0, 1)),
    )
    for index, (topic, counts) in enumerate(allocations, 1):
        y = 500 - index * 35
        pdf.drawString(30, y, str(index))
        pdf.drawString(80, y, topic)
        if index == 1:
            pdf.drawString(80, y - 14, "va nhac cu")
        for x, count in zip(columns, counts, strict=True):
            if count:
                pdf.drawCentredString(x, y, str(count))
        pdf.drawString(708, y, str(sum(counts)))
    pdf.drawString(80, 322, "So cau TN")
    column_totals = [
        sum(values) for values in zip(*(counts for _, counts in allocations), strict=True)
    ]
    for x, count in zip(columns, column_totals, strict=True):
        pdf.drawCentredString(x, 322, f"{count}TN")
    pdf.save()

    app, _ = fixture_app(tmp_path)
    with TestClient(app) as client:
        uploaded = client.post(
            "/api/input-documents",
            params={"filename": "fixture.pdf", "kind": "supplementary"},
            content=buffer.getvalue(),
        )
        assert uploaded.status_code == 201, uploaded.text
        evaluated = client.post(
            "/api/exam-formats/evaluate",
            json={
                **_chemistry_payload(),
                "formatId": "thpt-physics",
                "subject": "Vật Lý",
                "prompt": "",
                "uploadedFiles": [uploaded.json()["id"]],
            },
        )
        assert evaluated.status_code == 200, evaluated.text
    body = evaluated.json()
    assert body["inputWarnings"] == []
    parts = {
        part: [slot for slot in body["request"]["slots"] if slot["part"] == part]
        for part in ("P1", "P2", "P3")
    }
    assert [len(slots) for slots in parts.values()] == [18, 4, 6]
    assert parts["P1"][0]["topic"] == "Am hoc va nhac cu"
    assert [slot["level"] for slot in parts["P1"]].count("NB") == 9
    assert parts["P2"][0]["statement_levels"] == ["NB", "NB", "TH", "VD"]
    assert parts["P2"][1]["statement_levels"] == ["NB", "TH", "VD", "VD"]
    assert [slot["level"] for slot in parts["P3"]] == ["NB", "TH", "TH", "VD", "VD", "VD"]
