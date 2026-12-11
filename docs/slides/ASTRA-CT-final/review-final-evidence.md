# Final evidence review — assembled ASTRA CT deck

**Verdict: factual/evidence closure is not yet granted. Six concise correction groups remain below.** The principal benchmark numbers match the cited reports; the remaining problems concern unsupported history, omitted verification/recovery limits and claims broader than the implementation. These are source-consistency findings, not a request for a new benchmark.

Reviewed on 2026-12-01: all 17 content sections in `ASTRA-CT-slides.md` and the separate `ASTRA-CT-speaker-notes.md`. Rechecked the cited ASTRA Git objects and Lecturing files directly, rather than treating earlier review approvals as evidence. No authoring file was edited. No model, application, benchmark or compiler was run; no fresh GitHub/deployment status is claimed. This review covers the Markdown content and notes, not visual rendering or parity of the PPTX/PDF exports.

Reviewed input hashes:

- Slides: `001e5fafe959fd8f7dde35697f6b3b6d5197d2e70c6ac8117bc21e05b35fb53e`.
- Notes: `44fb508a35732e0a4d21e2945a5694e8d0589809c8afaad308f68b0bb36cba5e`.

Locations below use headings and exact phrases because assembly changed slide numbering during review. Apply the corresponding correction to both slide text and notes where repeated. Concurrent author edits were observed after the hashes above were captured; the six findings describe that pinned revision, not a verification that every finding remains in a later export. The follow-up metric definitions at the end address the subsequent cold-read request.

## Remaining blockers and exact fixes

### F1 — Unsupported Opus benchmark history

**Location:** “Tách vai trò; chọn model theo nhiệm vụ đã đo”, sentence “Opus 5.5 medium chỉ xuất hiện ở các cấu hình trước”, and its notes.

The cited loop report’s historical tables contain Haiku 4.5 and Haiku 5.5, not Opus. The RAG report documents Haiku/Sonnet probes. No primary record supporting the claimed earlier Opus/effort configuration is identified in the final source map, and a search of the pinned ASTRA documentation/evaluation/source records did not find it. This is an unsupported claim, not proof that no Opus experiment ever occurred. Repetition in Part D does not supply a primary source.

**Evidence:** ASTRA `e1d7af2:docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md`, §§3.1–3.3; `83c2263:docs/reports/RAG_BENCHMARK_REPORT.md`, §1.3.

**Replace the model paragraph with:**

> **Model:** benchmark v2 dùng nhãn proxy Haiku 5.5 theo báo cáo. Nguồn đang dẫn chưa có đối chứng v2 giữa các model hoặc các mức suy luận để chọn cấu hình tối ưu chung.

Remove the unsupported earlier-Opus sentence from the notes, or supply a distinct exact source before restoring it.

### F2 — v1 is misnamed as broad repair; the takeaway still assigns an isolated causal benefit

**Location:** heading “Loop v1 sửa rộng…” and takeaway “Chỉ sửa câu được chọn giúp giảm sửa nhầm trong mẫu”.

N7 describes v1 as another Blind Solver pass plus the union of warnings. It does not describe rewriting all Composer questions. The takeaway also attributes reduced mistakes specifically to selected-question repair, after correctly admitting that prompts, contracts and workflows changed together. The reported zero-regression observation can be stated without that causal attribution.

**Evidence:** ASTRA `e1d7af2:docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md`, §2, especially the “Cách vận hành loop=1” row; §3.2. The current targeted mechanism is supported by `dda6666:src/exam_baseline/thpt/repairs.py:20–28`.

**Replace the heading with:**

> Loop v1 giải lại và gộp cờ; v2 sửa theo câu — chưa phải đối chứng nhân quả

**Replace the takeaway with:**

> **Thông điệp:** Trong sáu lượt v2, báo cáo không ghi nhận câu đúng thành sai; chưa tách riêng tác dụng của định tuyến sửa. Mỗi cấu hình vẫn còn một câu sai không bị cờ.

**Add to the notes:**

> V1 gọi thêm Blind Solver và gộp cảnh báo; không mô tả nó là viết lại toàn bộ câu hỏi.

### F3 — The final assembly dropped the checkpoint qualification on 3/3 completion

**Location:** “Pipeline v2 đạt điểm cao hơn…”, row “Format + PDF (cổng bắt buộc) | 3/3 lượt v2 đạt” and notes.

The number is correct as eventual completion for the selected configuration. N7 explicitly says the two v2 runs labelled 101—one sequential, one parallel—completed after checkpoint continuation. The final notes no longer retain that qualification from Part D, so the prominent 3/3 can be mistaken for first-attempt reliability. The reported time also includes execution accumulated before the interruption.

**Evidence:** ASTRA `e1d7af2:docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md`, §§3.2 and 5.1.

**Replace the row with:**

> | Format + PDF, cấu hình song song | 3/3 lượt hoàn tất; lượt nhãn 101 cần chạy tiếp từ checkpoint |

**Add to the notes:**

> Cả hai lượt v2 mang nhãn 101 hoàn tất sau chạy tiếp checkpoint; 3/3 không phải tỷ lệ đạt ngay lần đầu. Thời gian báo cáo đã cộng phần thực thi trước lần dừng.

### F4 — “Verified” Geography inventory omits the source’s automated-only limitation

**Location:** “LLM đề xuất biến thể…”, “378/385 chuỗi đã xác minh”, and notes.

The counts are copied correctly, and the deck correctly separates source inventory from question quality. However, the same checkpoint’s “Not verified” section says **304 series relied only on automated extraction and had not been human-reviewed**; lesson IDs were assigned by subagents. Calling the series simply “đã xác minh” without that qualification makes the evidence stronger than the source establishes.

**Evidence:** `docs/plans/CHECKPOINT-2026-11-23-subagent-sweep.md:29`, `:42`, `:49`; the earlier 8/122 inventory is in `docs/plans/DESIGN-2026-11-23-passage-source.md:36`. These are separate inventories/units, not a same-denominator quality improvement.

**Replace the inventory paragraph with:**

> **Kiểm kê Lecturing, mốc 23/11:** 8/122 ngữ liệu Địa ban đầu có nguồn thật. Kho chuỗi sau đó ghi 378/385 chuỗi đạt trạng thái xác minh theo checkpoint, nhưng 304 chuỗi chỉ dựa trên trích xuất tự động, chưa người duyệt; 65/123 bài vẫn chưa có chuỗi. Đây chưa phải xác nhận học thuật hoặc chất lượng câu hỏi.

Carry the automated-only qualification into the speaker notes.

### F5 — Chat confirmation is stated as universal for writes

**Location:** chatbot flow “xác nhận hành động ghi” and notes “writes retain confirmation”.

That wording covers more actions than the source. At the pinned frontend snapshot, renaming a conversation and recording/cancelling local notes can write state directly after their guards; they do not all use the pending-confirmation path. Supported generation/verification/regeneration/approval operations have their own confirmation rules. The example about an answer edit may remain an illustrative guarded operation, but the architecture sentence must not promise a universal confirmation gate.

**Evidence:** ASTRA `1ace642:astra-frontend/src/App.tsx:1123–1128` (`RENAME`), `:1421–1445` (notes), contrasted with `:1387–1406` and `:1485–1488` (operations using `prepare`).

**Exact changes:**

- Replace “xác nhận hành động ghi” with **“xác nhận khi thao tác yêu cầu”**.
- Replace the notes’ “writes retain confirmation” with **“Each operation retains its own guards and confirmation policy; do not describe all local state writes as confirmation-gated.”**

### F6 — Lecturing intake history contains an unsupported exact count and merges broad/scoped book attempts

**Location:** intake-history row “ghi hai xung đột”; book notes “it stopped before inference”.

The cited SH12 checkpoint supports 40 addressed units and reporting inconsistent summaries, but does not establish exactly two conflicts in that replay. The book checkpoint distinguishes a whole-book preflight with zero provider calls from later scoped page-25 visual/summary/resolver activity. The notes’ blanket “stopped before inference” should identify the broad request, rather than describe the entire book experiment that way.

**Evidence:** `Grading_Tools/docs/data/SH12-MATRIX-FIDELITY-20261114.md:3–8`, `:22–27`; `Grading_Tools/docs/data/BOOK-INTAKE-20261116.md:64–78`.

**Replace the SH12 observation with:**

> Giữ đủ 40 yêu cầu có địa chỉ; báo mâu thuẫn bảng tổng hợp; replay offline không gọi model.

**Replace the book sentence in the notes with:**

> The 199-page local index completed without model calls. The unrestricted whole-book preflight stopped before provider calls; separate scoped page-25 attempts did use visual/summary/resolver calls but still did not accept a plan or generate an exam.

## Earlier findings closed in this assembly

- **E-R2:** 0.4570/0.9032 is now correctly described over the 31 positive cases with expected curriculum prefixes, separate from the eight gap cases. It is not answer accuracy.
- **E-R4:** 3/12 is final TEX completion, with two off/one on in case_01 and one completed pair. The deck no longer says every PDF was compiled and failed. The 6/9 failure attribution remains explicitly reported.
- **Targeted routing:** unknown/non-Composer cases correctly default to Solver; the text does not say that routing proves Solver caused the defect.
- **Main/branch and project boundaries:** notes separate the main ASTRA reference-text path from branch-only MAS planning and identify the intake/data experiments as Lecturing history.
- **Core arithmetic and resources:** 12+4+6=22; derivative and probability examples; 58→52/66, 54→46/66, 55→65/66, 63→65/66; 65/66≈98.5%; reported parallel time/token mean and spread all match their cited sources. The historical ratios are approximately 1.996× time and 16.477× tokens, correctly rounded and qualified as different historical setups, not an invoice or controlled causal comparison.
- **Chat:** 153+21+23=197 mixed records/scenarios, with 28 workflow turns and zero offline inference; the automated live phase’s 4+1+2+1=8 partition and zero academic writes are correctly retained.
- **Mutation/augmentation:** mathematical illustrations remain synthetic and semantic-diversity gains remain unmeasured proposals.

## Residual evidence limits, not new blockers

The separate 1/31 versus 31/31 topic-only comparison is explicitly attributed to a supplied benchmark brief and disclosed as lacking a local run receipt. I could not independently authenticate that brief, query set or implementation from the final source map. It may be retained only at that stated supplied-claim level; this review does not verify it as an ASTRA benchmark or main-path feature. It is distinct from E-R2’s 31 eligible positive cases.

The original Windows benchmark receipts, correctness-label procedure, paid invoices and independent teacher-quality judgments remain unverified and are already disclosed. Those limitations do not justify inventing replacement measurements or requiring a new live run for this wording review. After F1–F6 are applied consistently, the reviewed material claims can close at the documented **reported-result/source-inspection** level, not at independent experimental or release acceptance.

## Follow-up: exact meaning of 65/66 and provenance 0→100%

### 65/66 — denominator known; grading rubric and labeler not established

**Source-check result:** N7 establishes **three runs × 22 question instances = 66 per configuration**, and reports 65 as “Đúng” after repair. A P2 question is one of those 22 items even though it contains four statements. The cited report does **not** specify a complete grading rubric, state whether P2 required all four statements correct for this particular correctness count, define whether the scored criterion covers only the key or also the question and reasoning, or identify who assigned/validated these correctness labels. Its Windows JSON receipts were not opened. Do not invent any of those criteria or infer the grader from the report’s Git author.

There is a separate, verifiable **internal answer-agreement rule**: at runtime `3cd28cd`, `compare_answer` parses the four P2 truth values and returns `matched` only when the full ordered boolean list equals the Composer’s four-value key and Solver has status `solved`. `compare_answers` then increments its agreement count once per question. This proves **all-four agreement for that code metric**, not all-four gold correctness or the grading procedure behind N7’s 65/66. The comparison function itself compares answer fields; it is not an independent content/solution rubric. N7’s “Đúng” count must not be relabeled `agreed_count` without its original scoring evidence.

**Evidence:** ASTRA `e1d7af2:docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md`, §§3.1–3.2 and 5; `3cd28cd:src/exam_baseline/thpt/orchestrator.py:60–73`, `:90–117`, `:125–146`.

**Short safe slide wording:**

> N7 ghi nhận 65/66 câu đúng sau sửa, trên 3 lượt × 22 câu. Nguồn đang dẫn chưa nêu rõ quy tắc chấm P2, phạm vi tiêu chí “đúng” hoặc người gán nhãn.

**Short safe spoken clarification:**

> Chưa thể nói P2 chỉ được tính đúng khi cả bốn ý đúng trong con số 65/66, hoặc khẳng định mọi lời giải đã được chấm. Code đối chiếu nội bộ đòi cả bốn ý khớp giữa hai bộ đáp án; đó là chỉ số khác với độ đúng theo chuẩn độc lập.

If space is insufficient for both the score and this qualification, retain **“65/66 theo báo cáo; rubric/người chấm chưa rõ”** and explain the denominator orally. Do not substitute an invented definition for the missing rubric.

### Provenance 0→100% — coverage of metadata on 22 requested slots

**Source-check result:** E-R4’s per-run rate is:

`number of requested slots with a rag_evidence entry AND nonempty source_ids AND nonempty curriculum_unit_ids / len(request.slots)`.

The request has **22 slots**, so the reported endpoint values correspond to **0/22 off and 22/22 on per request**, aggregated as per-run means across the six requests in each arm for the Composer-stage comparison. This denominator remains the requested slots even where generation stopped after only 16 questions. It is **not** the 252 returned/evaluated questions, 126 generated questions per arm, number of source documents, or percentage of source assertions independently verified. The code checks the presence of IDs, not source authenticity, rights clearance, faithful use, or mathematical correctness.

**Evidence:** ASTRA `83c2263:src/exam_baseline/benchmarks/rag_ablation.py:414–427` (`composer_provenance_coverage_rate`), `:565–569` and `:598` (completed-run variant), `:881–885` (mean aggregation); `83c2263:docs/reports/RAG_BENCHMARK_REPORT.md`, §5.2; the 22-slot Request is fixed in `src/exam_baseline/thpt/models.py`.

**Short safe replacement for the provenance clause:**

> Độ phủ metadata RAG được báo là 0/22→22/22 vị trí câu yêu cầu: có cả mã nguồn và mã chương trình. Đây không phải tỷ lệ nguồn đã xác thực hay câu trả lời đúng.

Keep the token clause separate if retained: **“Composer lượt đầu dùng thêm trung bình khoảng 21,3 nghìn token/đề theo báo cáo.”** This is a different unit and metric from metadata coverage.

This follow-up checks definitions only. It does not supply the missing N7 grading evidence or independently reproduce either experiment. Changes to the slides and notes remain with the author; this reviewer has written only this review file.


## Final recheck and closure — 2026-12-01

**F1–F6 are closed. One remaining material wording correction is needed in the speaker notes; no new benchmark is required.**

This section supersedes the earlier six-blocker verdict for the revisions below. All 18 content sections and the separate notes were reread. Input hashes:

- Slides: `51b6fddd189c26b26b22487168b07ae1739cc6e02c148dc6ba7b69ba052ee995`.
- Notes: `b19cb1190e735811b1beffb81b484ace2fba4b0d596a949279f69ac65fb34471`.

Confirmed fixes: unsupported Opus history removed; v1 described as solve-plus-union without an isolated repair-causation claim; 3/3 explicitly includes run-101 recovery; the Geography example retains the 304 automated-only limitation; confirmation is operation-specific; SH12 and broad/scoped book attempts are correctly separated. Quality and resource tables retain the correct source values. The new 16.8% runtime reduction matches `(223.8−186.2)/223.8`; it is scoped to the reported sample, not teacher time or billing.

**Remaining correction — notes §16 only:** the slides dropped the provenance headline, but the notes still say “RAG-on increased source provenance from 0% to 100%” without defining its denominator or its metadata-only test. Replace that clause with:

> Reported RAG metadata coverage rose from 0/22 to 22/22 requested question slots: an entry has both nonempty source IDs and curriculum IDs. This is not verified-source coverage or answer correctness.

Source: ASTRA `83c2263:src/exam_baseline/benchmarks/rag_ablation.py:414–427`; aggregation `:881–885`. Keep the separate token clause as **“First-pass Composer usage increased by about 21.3k tokens per exam on average, according to the report.”** Once this clause is replaced, this recheck has no remaining material blocker within its stated evidence boundary.

**65/66 clarification:** the current slide transparently says the labels are reported and P2 scoring records are unavailable; it does not invent all-four gold correctness. For a complete answer to the cold reader, the notes can use this exact sentence:

> N7 reports 65/66 question instances over three 22-question runs; the cited report does not identify the labeler or fully define the P2 rule or whether correctness covers keys alone versus question and reasoning. Internal P2 answer agreement requires all four values to match, which is a separate metric.

The earlier follow-up supplies the direct code/report references. No grading rule, human labeler, new experimental result or release acceptance is inferred. No new benchmark is needed for this closure. Only this review was written; deck sources and exports were not edited by this reviewer.


## Final closure — frozen sources, 2026-12-01

**CLOSED: no remaining material factual/evidence blockers in the reviewed Markdown slides and speaker notes.** This supersedes the earlier remaining-notes-§16 correction.

Read back the final notes §16: provenance is now explicitly metadata coverage of 0/22→22/22 requested slots with both source IDs and curriculum IDs, averaged over six requests per arm; it is not verified-source coverage or answer correctness. The approximately 21.3k-token increase is separately identified as first-pass Composer usage per request. These definitions match the already-checked `83c2263:src/exam_baseline/benchmarks/rag_ablation.py:414–427,881–885` and RAG report §5.2.

Read back the final score wording: 65/66 remains a reported result, with P2 scoring rules, the scope of “correct” and the labeler explicitly unspecified. No scoring criterion was invented. F1–F6 remain closed under the preceding recheck.

Frozen source SHA-256:

- `ASTRA-CT-slides.md`: `3b080a3520a32da0c2ca1aecdb0f93b60fd744d3b47f4f3b63cd10ba88190d1f`.
- `ASTRA-CT-speaker-notes.md`: `35848c7089a4576caefcee5b54354537d3bac6ab7c9db3335e47588467daf7a1`.

Closure is limited to factual/source consistency at the reported-result/source-inspection boundary. It does not reproduce benchmark receipts, independently grade academic content, or certify rendering parity in a rebuilt PPTX/PDF. No new benchmark is required. Only this review file was changed by this reviewer.
