# Connected THPT UI

The integration branch combines `main` (`f6b7ea8`) with `uiux2` (`7897b79`).
The first supported engine is **Toán THPT**, using the original locked template:
12 MCQ, 4 true/false questions with four statements each, and 6 short answers.
The workspace also supports V-ACT, additional THPT subjects and user-uploaded references.
The original integration notes below describe the Toán THPT path.
The detailed setup still opens a custom workspace directly; free text becomes Composer requirements.

## Run locally

Run from the repository root in PowerShell. Keep your existing `.env` and model key private.

```powershell
.\.venv-win\Scripts\python.exe -m pip install -e ".[dev]" -c requirements-tested.txt
git fetch --no-tags origin 8b8fb7b09182b3d9d1eee0b95818027f52ab004d
.\.venv-win\Scripts\python.exe -m uvicorn exam_baseline.main:app --host 127.0.0.1 --port 8000
```

In a second terminal:

```powershell
cd astra-frontend
npm.cmd ci
npm.cmd run dev -- --host 127.0.0.1
```

Open the URL Vite prints. Its `/api` proxy forwards to the backend on port 8000.
The frontend defaults to API mode. `.env.example` documents `VITE_SERVICE_MODE=api`
and `VITE_API_BASE_URL=/api`; no model key belongs in any `VITE_*` variable.
`ASTRA_API_PROXY_TARGET` can select another backend for local testing.

Backend settings:

- Existing `EXAM_PROVIDER=chat_completions`, model, key and compatible endpoint configure inference.
- `EXAM_UI_OUTPUT_ROOT=runs/ui` stores SQLite receipts and per-job artifacts.
- `EXAM_RAG_CORPUS_REF` defaults to the pinned commit above.
- `EXAM_RAG_PACK_DIR` optionally selects a portable pack exported by `rag_workflow.profile_pack`.

No corpus history is merged into application code. The release loader verifies its manifest/hashes.
Use one backend worker. This local job runner is not a distributed queue.

## Teacher workflow

1. Choose **Soạn từ mẫu**, or open **Soạn chi tiết** and then choose its generation setup.
2. The backend catalog supplies the authoritative 22-question, 90-minute format.
3. Start generation. Progress reports real RAG/Composer/Illustrator/Solver/Reviewer stages.
4. Inspect all three question types, source warnings and proposed answers in the HTML editor.
5. Open **Xem trước PDF** and wait for the local compiler. Check the actual template and TikZ.
6. Click **Đã kiểm tra, phê duyệt bản này** to approve the exact revision/content hash.
7. Download the student `.pdf`/`.tex` or separate teacher answer `.json`.
8. Editing or regenerating a question preserves its stable ID and invalidates approval.
   Reopen the current PDF before approving again; old preview URLs return 409.

The PDF viewer was integrated by the UI team in `6ac1ba0`. It uses the revision-bound
backend preview, including compilation states/errors, diagnostics and visual warnings.
HTML remains the question editor; PDF is the canonical visual preview. Install a local
compiler using `python scripts/install_latex_compiler.py` or configure an existing compiler.
The first compile may download TeX support packages. On Windows, compilation stages
under `EXAM_LATEX_CACHE_DIR/previews/` to avoid deeply nested job paths; final PDF/logs
remain attached to the job's current revision/source hash. No model call occurs for preview.
Exact endpoints are in the [PDF preview handoff](FRONTEND_PDF_PREVIEW_HANDOFF.md).
DOCX is not implemented for this path.
The older generic exporter and CLI flows are unchanged.

## Backend contract

| Endpoint | Purpose |
|---|---|
| `GET /api/health` | Service and provider configuration status, without credentials |
| `GET /api/exam-formats` | Versioned format catalog and capabilities |
| `POST /api/exam-formats/evaluate` | Validate scope and return the resolved THPT/RAG matrices |
| `POST /api/exams/generate` | Start or recover a job using a required `Idempotency-Key` header |
| `GET /api/exams/{jobId}/status` | Recoverable progress, terminal state and structured errors |
| `GET /api/exams/{jobId}/events` | SSE current snapshots; reconnecting receives current state |
| `GET /api/exams/{jobId}` | Structured questions, revision/hash, source warnings and provenance |
| `PUT /api/exams/{jobId}/questions/{id}` | Validated edit with expected exam revision |
| `POST /api/exams/{jobId}/questions/{id}/regenerate` | Targeted Composer repair, illustration and independent Solver check |
| `POST /api/exams/{jobId}/approve` | Human approval bound to revision and content hash |
| `POST /api/exams/{jobId}/preview` | Start/reuse local compilation for the requested revision/hash |
| `GET /api/exams/{jobId}/preview` | Poll compilation state; use returned PDF/log URLs |
| `GET /api/exams/{jobId}/preview.pdf` | Inline student draft PDF, bound to revision/hash |
| `GET /api/exams/{jobId}/preview.log` | Local compilation diagnostics |
| `GET /api/exams/{jobId}/export?type=STUDENT_EXAM&format=pdf` | Reviewed student PDF; preview must be ready |
| `GET /api/exams/{jobId}/export?type=STUDENT_EXAM&format=tex` | Reviewed student LaTeX |
| `GET /api/exams/{jobId}/export?type=TEACHER_KEY&format=json` | Reviewed teacher answers |

See `/docs` for exact request schemas. A passing-scope request is in
`examples/ui/thpt_request.json`. Stable IDs are `P1-1..12`, `P2-1..4`, `P3-1..6`;
the UI's numeric ID is only a per-job display/edit address.

Missing/unsupported scope is HTTP 422. Reusing an idempotency key for different input,
stale edits/approval, changed artifacts or an unapproved export is HTTP 409.
Generation failures remain inspectable through the job status and private report.
After a server restart, interrupted jobs become explicit failures; they are not silently
regenerated. Completed jobs/approvals persist. Browser workspaces/job IDs survive reload
in local storage; deleting a workspace removes its local state, not the server artifact.

## RAG and agent boundaries

`ui/jobs.py` resolves the matrix, calls the pinned RAG release, then passes the rich
`mas_intake_rag` handoff through `intake.encode_thpt_retrieval` into the native THPT engine.
The adapter keeps the original RAG metadata, grade prerequisites, warnings and gaps.
It binds every returned question ID exactly once and groups full evidence by part.
Composer receives only its own section's evidence. Solver receives student content and
drawings, never reference answers, RAG text or Composer keys.

The catalog explicitly selects `fallback_with_warning` for RAG's three-level NB/TH/VD
scheme. A VDC request stays VDC in MAS; RAG's fallback warning remains visible.
Retrieval gaps stop generation. Research corpus data is not marked teacher-approved.
Reviewer runs once during initial generation. User-requested regeneration does not run
a second Reviewer, and always returns to human review.

## Checks

```powershell
.\.venv-win\Scripts\python.exe -m pytest -q
.\.venv-win\Scripts\python.exe -m ruff check src tests scripts/ui_browser_smoke.py
.\.venv-win\Scripts\python.exe -m rag_workflow.eval --acceptance --corpus-ref 8b8fb7b09182b3d9d1eee0b95818027f52ab004d --out runs/ui-rag-acceptance.json
cd astra-frontend
npm.cmd test
npm.cmd run lint
npm.cmd run build
```

For the browser check, install `requirements-browser.txt` and Chrome, then run from the root:

```powershell
.\.venv-win\Scripts\python.exe scripts/ui_browser_smoke.py
```

This uses real pinned RAG and native agents with **explicit replay model responses**.
It checks real local PDF compilation with native TikZ, the UI approval gate, student
PDF/LaTeX export, editing, stale-preview rejection and local workspace restoration.
Install a compiler before this check. Only model responses are replayed; the pinned RAG,
HTTP servers, Chrome, native renderer and TeX compiler run for real.
It does not measure model accuracy. Add `--live` only to use the configured external model.
Live mode sends retrieved context to that provider and stops at pending human review;
it does not automate approval or export of the generated exam.
Screenshots, logs and receipts stay under ignored `runs/ui-smoke/`.

## User input documents

Teachers can attach **Đề mẫu**, **Ma trận** or **Tài liệu thêm** from the chat composer
or the template setup dialog. Choose the role before selecting one or more files.
Expand a filename to inspect the extracted text preview; remove it before generation
to exclude it. Successful uploads remain selected when another file fails.
Workspace attachments persist when reopening a saved workspace after a browser/server restart.

Supported files include native-text, scanned and mixed PDFs, DOCX, UTF-8 TXT/Markdown,
CSV and JSON. The [upload policy](../../src/exam_baseline/resources/input_documents_v1.json)
allows five files per request, 10 MiB and 20,000 extracted characters per file,
100 PDF pages and 20 MiB of expanded DOCX content. Empty, corrupted, oversized and
password-protected files return explicit errors.

ASTRA stores scan pages in the original PDF with a pending-visual-read warning.
Confirmed THPT planning uses the MAS visual callback and its page and image limits.
For direct Anthropic or Chat Completions connections, use a vision-capable model and
set `EXAM_SUPPORTS_IMAGES=true`. Other generation paths require searchable text for
image-only uploads.
PDF matrices keep the native text path when the table matches the preset. If that
path cannot read the table or the file needs visual reading, MAS receives the original
PDF. Each preset question or statement must have a file-backed cell before Composer
can use the recovered matrix. A teacher checks the result against the original.

`GET /api/input-documents/policy` supplies the server's limits and allowed extensions.
`POST /api/input-documents?filename=...&kind=sample_exam|matrix|supplementary` receives
raw file bytes (`application/octet-stream`) and returns `input-document-v1` metadata,
an opaque UUID and a 600-character preview. Send UUIDs in `uploadedFiles` to the existing
evaluate/generate endpoints; paths or filenames are rejected. Unknown/duplicate IDs fail
before generation. No multipart dependency is needed.

Only extracted text and metadata (original filename, role, byte count, SHA-256 and UUID)
are saved in ignored `EXAM_UI_OUTPUT_ROOT/input-documents/`; original binary files are
not retained. Removing an attachment excludes it from future requests; existing job
snapshots and stored references remain available for reproducibility. This follows the
existing local single-server workspace model, with no additional sharing boundary.
Composer receives references marked as untrusted data, including during targeted repair.
Math RAG evidence and missing-evidence checks remain active. Blind Solver receives
student content and drawings without uploaded references or reference answers.

Validation:

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/api/test_input_documents.py
cd astra-frontend
npm.cmd test
npm.cmd run lint
npm.cmd run build
cd ..
.\.venv\Scripts\python.exe scripts/input_documents_smoke.py
```

The browser test starts the built frontend and real API, uploads synthetic files through
Chrome, checks removal/errors and both generation entry points, reopens saved attachments,
and captures desktop/mobile screenshots in ignored `runs/input-documents-smoke/`.
It uses synthetic retrieval and explicit replay model responses; it does not establish
live model quality, matrix adherence or OCR support. It never approves or exports a paper.
