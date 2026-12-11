# ASTRA Computational Thinking — speaker notes, evidence and slide flow

**Status:** Reviewed narrative assembled from four independently written parts, cross-checked by their authors, then edited for slide length. Use this file for the spoken explanation and source review; the slide deck itself is intentionally lighter.

**Suggested duration:** 12–15 minutes, about 45–60 seconds per content slide. The duration is a planning estimate, not a measured rehearsal.

## Throughline

The talk follows **problem → pattern recognition → abstraction → decomposition → algorithmic design → measurement**. The repeated question is: what does the teacher need to provide, what can the system safely infer, which stage owns each decision, and what evidence shows the decision helped?

The intended product scope includes seven THPT subjects and V-ACT. The strongest generation benchmark cited here is much narrower: a THPT calculus/integral test. Lecturing-source input and data work is presented as project history and design learning, not as proof that the same feature exists in the current ASTRA route.

## Slide notes

### Cover — ASTRA: Từ yêu cầu đến đề có thể kiểm chứng

Frame the product as an exam workflow, not a general-purpose AI tutor. The claim to establish is that explicit requirements, bounded agent roles, checks, and teacher approval make the output easier to inspect. Do not promise fully autonomous exam quality.

### 1 — Giáo viên cần đề đúng yêu cầu, không chỉ câu chữ trôi chảy

Read the four lines as the human-language problem statement. Teachers need a paper that follows their chosen scope and structure; a fluent answer can still be wrong or incomplete. The intended output is a student paper, a separate teacher key/solution, and review findings. The end-to-end accepted PDF is not yet established by the RAG run evidence.

### 2 — Một yêu cầu nhỏ cho thấy đầu vào nào phải đi với đầu ra

Use the paired sample to show that input and output are connected by the same question ID. Check the arithmetic live if asked: for `f(x)=2x²`, `f'(x)=4x`, so `f'(2)=8`, option C. The example is synthetic and not an ASTRA model output. Its review notice is deliberately a speaker-authored label, not a product screenshot or observed UI notice.

### 3 — Từ lời nhờ đến đặc tả đầu vào và đầu ra

Explain `String`, `List`, and the named records with ordinary language. A question includes identity, part, topic, difficulty, type, score and content; the teacher key links the answer and explanation to that identity. The application’s approval action is separate from generating a candidate. File extensions in the brief are proposal/configuration declarations, not proof that every input/output route was accepted. Intended scope: Math, Physics, Chemistry, Biology, History, Geography and English at THPT plus V-ACT. The brief excluded Literature because the focus is not multiple-choice and excluded Informatics, Technology and Economics & Law Education because source material is limited. These are scope decisions, not claims that other subjects cannot be tested.

### 4 — Phạm vi dự kiến rộng hơn phạm vi đã đo

Distinguish intended product scope from evaluated scope. The proposal includes seven THPT subjects and V-ACT, with optional matrices and reference files. The generation result of 65/66 applies to three calculus papers per configuration. It does not establish quality across all subjects, file formats or export routes. The excluded subjects reflect the team’s initial scope and available material, not a claim that they cannot be supported.

### 5 — Cấu trúc đề lặp lại; câu hỏi thì thay đổi

The repeated counts are from the ASTRA THPT Math fixed frame: 12 P1 multiple-choice, 4 P2 true/false questions with four statements each, and 6 P3 short answers. This is one defined frame, not a survey over all national exams. The two derivative examples are synthetic: they show a local mathematical pattern (same power rule, changed coefficient) and support a parameterized slot. Explain the boundary of abstraction: it may ignore exact wording during structural checks, but solving and review must retain the full question text, figures and conditions.

### 6 — Chia bài toán thành năm phần, rồi quy định thứ tự xử lý

Map each component to a handoff: intake produces a request/blueprint; retrieval produces source evidence per slot; composition produces questions; blind solving/review produces findings; teacher approval/export produces the deliverable. The algorithm shown is a conceptual end-to-end design, not a claim that every stage was exercised in one live run. The main ASTRA UI inspected sends file IDs and uses extracted text as reference material; the separate MAS planner integration was on a branch at the source snapshot. Do not draw the branch-only planning path as if it were already the main UI path.

### 7 — Đọc nhiều bước để biết khi nào phải dừng

This slide is explicitly **Lecturing history**, not an ASTRA product result. SH12 retained 40 addressed requirements and reported inconsistent summaries; the cited checkpoint does not establish exactly two conflicts. A staging run with ten images received all ten replies, but four remained partial and the resolver timed out; it stopped before acceptance or generation. The 199-page local index completed without model calls. The unrestricted whole-book preflight stopped before provider calls; separate scoped page-25 attempts used visual/summary/resolver calls but still did not accept a plan or generate an exam. Public book intake later narrowed to small files. Current Lecturing small-file limits and ASTRA’s own 5-file/10-MiB configuration differ; never transfer one project’s cap to the other. The lesson is that a file response, page index or schema-valid object is not proof of complete semantic reading.

### 8 — Hai phép đo truy xuất trả lời hai câu hỏi khác nhau

Keep the two retrieval experiments separate. The 31-query “topic-only” comparison is stated in the user-provided benchmark brief; no matching local run receipt was found or replayed during this work. The observed distinction is usability: with correct subject/grade labels, the old method also reached 31/31, so the topic-first result does not claim greater maximum retrieval quality. E-R2 is a separate ASTRA report: the 0.9032 vs 0.4570 Curriculum Precision is averaged over 31 positive cases with expected curriculum prefixes; its 8 negative/gap cases have a separate metric (7/8 correctly handled). Neither metric is answer correctness.

### 9 — Đổi thứ tự tạo mã đề; đổi cách suy luận cần phép kiểm mới

Lecturing’s `variant_shuffle.py` stores a mapping that lets the answer key follow shuffled question and option order. That is presentation diversity, not semantic diversity. The ball-drawing variants are synthetic examples: changing display order, representation, the event being asked, or replacement conditions are four different operations. Only the first has corresponding implemented shuffle code in the cited project. The mutation variations need code-level answer/key checks and an independent solve; there is no benchmark for novelty, duplicate rate, teacher effort or student outcomes.

### 10 — LLM đề xuất biến thể; nguồn và phép tính vẫn phải kiểm

The source-grounded augmentation design is from Lecturing. It proposes keeping real data, source locator and use rights fixed while allowing an LLM to suggest wording/question-form changes; deterministic code recalculates numerical results. The Geography checkpoint records 304 series supported only by automated extraction and not human-reviewed. Its inventory status does not establish academic correctness or ASTRA question quality. Some source-policy wiring exists, but there is no controlled benchmark showing that LLM augmentation increases semantic diversity or correctness. The requested next evaluation should compare original, rule-based mutation, LLM augmentation and hybrid on the same matrix and scoring rubric.

### 11 — Tách vai trò để kiểm tra độc lập hơn

Composer writes the item, Illustrator supplies requested drawing code, Blind Solver receives the student-facing question without the Composer’s key, and Reviewer compares the evidence. Code checks stable structure and supported calculations. “Blind” means the answer key is not passed into the Solver packet; it does not prove that a stem or diagram cannot hint at the answer. All roles may share model-family biases. The v2 benchmark uses the proxy label Haiku 5.5 in the report. The cited sources do not establish a same-v2 comparison across models or reasoning effort levels. No general optimum is demonstrated.

### 12 — Từ giải lại và gộp cờ sang sửa theo câu

V1 calls an additional Blind Solver pass and unions its warnings; do not describe it as rewriting all questions. N7 reports 66 questions per configuration as three run labels × 22 questions. The labels 101/202/303 do not independently establish random seeds. Under v1, the reported Haiku 5.5 correct count fell from 58 to 52 sequentially and 54 to 46 in parallel, while false alarms grew. Under v2, the report records 55→65 sequential and 63→65 parallel, with zero observed degradation across six v2 runs. Each final configuration still had one wrong question unflagged. The Reviewer/repair logic routes Composer only when the issue is explicitly attributed to the authoring stage; other or unknown issues go to Solver, without proving Solver caused the error. V1/v2 changed prompt, contract and workflow, so the table is not a matched causal comparison.

### 13 — Chatbot chuyển ý định thành hành động có giới hạn

Use the four examples to show that a shared object (“answer 5”) can mean a read, a check, a write, or a no-op. The implemented architecture separates a finite capability catalog, semantic intent, local state checks and existing handlers; Each operation retains its own guards and confirmation policy; not all local state writes are confirmation-gated. The offline set has 197 entries (153 semantic records, 21 workflow scenarios/28 turns and 23 adversarial fixtures), supplied expected frames and zero model inference. In the 27 November automated live phase, 8 upstream attempts partition into 4 successful remote workflows, 1 later-corrected product failure, 2 harness exclusions and 1 timeout; two local successes made no upstream call. Later records show session usage reached 12. The phase made no exam-generation, approval or export request. It is evidence for bounded transport/workflow handling, not independent live language accuracy or end-to-end academic completion.

### 14 — 65/66 là kết quả trên ba đề Toán thử nghiệm

All v2 rows use the reported Haiku 5.5 configuration. The target v2 parallel setting is reported at 3/3 Format/PDF, 65/66 recorded-correct questions, zero degradation in six runs, one unflagged error, and zero false alarms; the sequential setting has two false alarms. Both v2 runs labeled 101 completed after checkpoint continuation; 3/3 is not first-attempt success. The 186.2-second value is a mean per 22-question run across three labeled runs, through PDF compilation, including accumulated execution before interruption; it excludes teacher review time. Parallel token usage (161,344 ± 14,327) is reported usage, not an invoice. Sequential token totals are lower bounds. The historical one-shot Haiku 5.5 reference (50/66, 93.3 s, 9,792 tokens) came from another historical setup; the ~2× time and ~16.5× tokens are system-level reference ratios, not isolated causal effects of multi-agent design or repair. The correctness labels and external run receipts were not independently audited here. The report does not define a complete P2 gold-scoring rule, the scope of correctness over keys/questions/reasoning, or the labeler. Do not infer the internal all-four answer-agreement rule to be this independent grading rubric.

### 15 — Trong mẫu v2, song song nhanh hơn 16,8%

Both v2 schedules have 65/66 reported-correct questions. The measured mean decreases from 223.8 to 186.2 seconds, or 16.8%, through PDF; teacher review is excluded. Sequential token counts are lower bounds. The historical one-shot comparison is a system reference, not a controlled causal test. Token volume is not a paid cost measurement.

### 16 — Tìm nguồn tốt hơn chưa chứng minh toàn luồng tốt hơn

E-R4 scheduled 12 generation runs (two cases × three labels × two RAG arms), each with multiple provider calls and possible checkpoint continuation. Only three reached final TeX, all in `case_01` (two off, one on); only one off/on pair completed, and no `case_02` run completed. The report recorded no successful PDF. The report attributes six of nine failed runs to a Solver P3 unit/percent contract problem, but this does not prove RAG had no influence on other outcomes. RAG metadata coverage rose from 0/22 to 22/22 requested slots with both source IDs and curriculum IDs, averaged over six requests in each arm; this does not measure verified sources or answer correctness. First-pass Composer usage increased by approximately 21.3k tokens per request in the report, a separate resource metric. The harness may label failures before the compile stage `not_run`; do not say all 12 PDFs were compiled and failed.

### 17 — Bằng chứng cần có trước khi nói “sẵn sàng dùng”

The next experiment should hold the matrix and scoring rules constant, include source-validity and blind human labels, and report all failed runs in the denominator. The mutation study should compare original, rule-based, LLM and hybrid arms, with semantic families and near-duplicates labeled independently. The chat study should measure free-form intent accuracy with new teachers and trace confirmed actions to completed/exported artifacts. The input study should score content completeness separately from file parse success, especially for scans, tables and figures. Teacher revision time and actual paid cost per approved paper remain unmeasured.

### 18 — CT không làm AI không thể sai — CT cho biết cần kiểm điều gì

Close by mapping each pillar to a decision: pattern recognition identifies repeated exam structure; abstraction makes stable slots; decomposition assigns separate responsibilities; algorithmic design orders checks, repairs and stopping conditions. The product claim is modest: ASTRA makes the exam workflow more inspectable and keeps the teacher at the final decision point. It does not prove all subjects or input types work, and it does not eliminate the need to check the content and printed output.

## Source map

- **Course framework and feedback:** `Slide01-IntroCompThinking (1).pdf`; `Slide03-Mastering_Decomposition (1).pdf`; `Slide04-Mastering_Pattern_Recognition (2).pdf`; `Slide05-Mastering_Abstraction (1).pdf`; three photos `IMG_6D3141A53BB1-1/-2/-3.jpeg`.
- **ASTRA architecture/UI snapshot:** source baseline `dda66661fcc8cde37c85e7d55d8857ecb8cc9764`, frontend update `1ace6422011fb180e98e4a00bcae2c4d5f4b08a3`; current-source inventory at `/Users/huynguyen/Documents/ASTRA/tmp/astra-workflow-delivery-2026-11-30-reviewed/docs/slides/astra-workflow-inventory.md`.
- **Loop benchmark:** `ASTRA@e1d7af2:docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md`; final source-review notes `docs/slides/review-evidence.md` (E3, E6, E8).
- **Retrieval/RAG:** `ASTRA@83c2263:docs/reports/RAG_BENCHMARK_REPORT.md`; `docs/slides/review-evidence.md` (E1, E2, E7, E10). The 31-query topic-only comparison is from the user-provided benchmark brief and was not locally replayed here.
- **Lecturing intake/augmentation/history:** `Grading_Tools/docs/data/SH12-MATRIX-FIDELITY-20261114.md`; `INTAKE-WORK-QUEUE-20261115.md`; `BOOK-INTAKE-20261116.md`; `SMALL-LESSON-INTAKE-20261116.md`; `docs/plans/DESIGN-2026-11-23-passage-source.md`; `CHECKPOINT-2026-11-23-subagent-sweep.md`; `Grading_Tools/exam_generator/variant_shuffle.py`.
- **Chat:** `ASTRA@ad19498:docs/agent-main-v2/LIVE_CHAT_RESULTS.md`; `LIVE_CHAT_COMPLETION_SPEC.md`; `eval/agent-semantic/` corpora. The offline set uses synthetic expected frames; live evidence covers only a bounded development phase.

## Evidence labels used

- **Reported benchmark:** a result stated in the cited report; not independently re-executed in this presentation task.
- **Source inspected:** behavior traced in code at a pinned snapshot; not necessarily exercised in the main app.
- **Lecturing history:** input/data work in the Lecturing repository, not an ASTRA runtime result.
- **Proposal / not measured:** a design direction that still needs a controlled experiment.

## Rehearsal checks

A cold reader should be able to answer: what goes in; what comes out; how the four CT pillars change the design; what v1 did wrong; why v2 targeted routing was introduced; what the benchmark measured; what it did not measure; why a teacher still reviews the paper. During rehearsal, ask a second nontechnical listener to explain the `3/12` and `65/66` results back in their own words.
