# ASTRA role context matrix

Source-reviewed draft · 2026-12-01. For slide development; no new experiment, model call or application change. Read the exact-source ledger in [pipeline-context-evidence.md](pipeline-context-evidence.md). All failure examples below are constructed explanations, not observed benchmark items.

## Pins and semantic boundary

- **Core:** `dda66661fcc8cde37c85e7d55d8857ecb8cc9764` in `/Users/huynguyen/Documents/ASTRA`.
- **Runtime:** `3cd28cd9bfcc3d5ab4294601ddc1ad041038c7b4` in that repository.
- The main matrix describes **THPT Math runtime**. Core and V-ACT differences are explicit below. Do not merge their field names, access rights or repair policies into a fictional single implementation.

An agent receives **role instructions + a scoped task packet + an output schema**. “Blind” means withholding private writer answers and authoring evidence from the solve; it does not mean removing legitimate shared passages, necessary drawings, or instructions telling the agent how to return its answer. Source-level access is not rendered-PDF inspection.

## Slide-sized role summary

| Expected task | Required context and causal need | Withheld data | Output / check |
|---|---|---|---|
| **Composer:** construct each planned item and its proposed answer. | Ordered slots define what to assess; requirements bind teacher intent; scoped references supply knowledge/examples; the output schema separates student content from private answers and visual requests. | Other sections' slots are excluded from this section packet; the full example section is blanked when any current slot has curriculum IDs. References are not assumed answer-free. | Questions, choices/statements, private keys/solutions and `illustration_request`; typed shape, ordered IDs, content syntax and supported numeric receipts are checked. |
| **Blind Solver:** derive an answer from the task given to a student. | Projected stems, options and statement text specify the task; drawing source supplies required visual facts; fresh solving rules require reasoning and ambiguity handling. Shared passages/tables are included by the V-ACT adapter. | Composer key, private solution, slot objectives, retrieved answer-bearing examples and private intent are absent from the initial solve packet. | Independent reasoning, answer and per-item `status`; coverage/order, typed contract and supported calculation receipts are checked. Ambiguity is a possible finding. |
| **Illustrator:** turn the specified mathematical visual into drawing data/code. | The request's question ID binds the asset; stem explains its local use; description supplies equations/coordinates/labels/units. | Private key and solution, the teacher matrix, references and unrelated questions are absent from the THPT drawing request. | Native TikZ, or structured variation-table data rendered by code; exact requested visual coverage and allowed drawing syntax are checked during rendering. |
| **Reviewer:** inspect both attempts, determine the defect and identify its owner. | Full writer question records, Solver results, requested matrix/requirements, drawings and rendered LaTeX source support recalculation, compliance checks and attribution. | Raw `rag_evidence` records are excluded from `matrix`; selected provenance metadata is supplied separately. **The Reviewer is allowed to see Writer keys.** `matrix` still retains `reference_material`; do not call it reference-free. | `approved` / `needs_revision`, checked IDs and actionable issues with `question_id`, `kind`, `message`, `target=composer/solver/unknown`. A mismatch triggers investigation, not automatic writer blame. |

Sources: runtime `thpt/agents.py:120–168,171–202,264–294,320–354,365–406,448–472`; `thpt/orchestrator.py:161–215,426–447,472–527`; `thpt/rendering.py:102–142`; `thpt/models.py:25–65,80–127,172–245`. Full paths, exact quotes and pins: E01–E10 in the evidence ledger.

## Composer: field → reason → possible failure

Expected job: write a requested section, with a coherent proposed key/private solution and complete student-facing givens. Knowing the intended answer can help construct an item backwards; it does not entitle the writer to leave its assumptions unprinted.

| Actual packet field | Why this context is needed | Constructed failure if absent or misused | Output/check linked to it |
|---|---|---|---|
| `part`; `slots[].id/part` | Fix the ordered work unit and identity of each item. | A valid question lands at the wrong address or a section omits an item. | Section schema and `validate_section` compare ordered IDs with the request. |
| `slots[].topic`, `objective`, `level`, `statement_levels`, `curriculum_unit_ids` | Define the assessed content and demand, including individual true/false statements. | An item is mathematically valid but tests the wrong objective, or an easy item is merely labeled advanced. | Composer instruction binds these fields; Reviewer checks alignment. This is not a deterministic proof of cognitive level. |
| `requirements` | Carry teacher constraints that slots alone do not express. | A required contextual setting or exclusion is ignored. | Reviewer receives request requirements to inspect compliance. |
| `reference_exam`, filtered `reference_material`, matched RAG text | Provide examples and content evidence without requiring the model to invent the requested curriculum detail. `reference_exam` is empty for the whole part if any slot has curriculum IDs; untagged common references remain available. | Copying a reference answer or silently importing its domain restriction can yield an apparently coherent private solution to an incomplete new item. | Instructions treat evidence as data, prohibit copying, and require all mathematical visual data in `illustration_request`. |
| `feedback`; runner-added `output_schema` | Bind correction to prior work and define separate fields for student content, answers and visual requests. | A replacement changes IDs or puts a worked answer in the student stem. | Contract and ordered-ID checks; semantic answer-leak checking still depends on review. |

Withheld/scoped: other parts' slots; other parts' explicitly tagged references; conditional full reference section. This is not a claim that Composer lacks a key: `Question.answer`, `Question.solution` and per-statement private fields are its output. E01–E03.

## Blind Solver: field → reason → possible failure

Expected job: solve, without repairing the student question or consulting its intended answer. The initial THPT call sends only `questions=student_view(...)` and `drawings=...` as task data; the runner supplies system instructions and schema separately.

| Actual packet field | Why this context is needed | Constructed failure if absent or contaminated | Output/check linked to it |
|---|---|---|---|
| `questions[].id`, `stem` | Bind the derivation to the actual printed problem and all necessary givens stated there. | Solving a different problem, or importing hidden `x > 0`, can conceal a missing condition. | One result per ordered question; independent reasoning and per-entry status. |
| `questions[].choices` | Establish the candidate answers and their exact labels. | A correct value is reported under the wrong letter, or two equivalent valid options go unnoticed. | Prompt checks uniqueness; coverage and typed answer contract do not prove uniqueness by themselves. |
| `questions[].statements` as text only | Preserve each true/false assertion while hiding its proposed verdict and private solution. | A solver uses the writer's true/false pattern rather than evaluating each claim. | P2 individual statement evidence/conclusions; supported exact checks are validated. |
| `drawings.drawings[].question_id/latex` | Supply the same mathematical visual source that the renderer uses. | A missing axis, unit or relationship forces a guess; solving text alone misses a diagram error. | Source/math consistency checks; no claim that a rendered PDF was seen. |
| **V-ACT adapter:** `passages`, `questions[].passage_id`, ordered `question_ids` plus batch drawings | Shared reading text and tables are legitimate student information; bindings keep an entire group interpretable. | A reading question without its passage is unanswerable even though keys were correctly hidden. | Batch coverage/bindings; missing data should be flagged. E11. |
| Role instruction + `output_schema` | Tell the model to derive independently, check units/domain/rounding and return structured evidence. | Copying another answer or guessing a missing condition defeats the check. | THPT uses `status=solved/ambiguous/unsolvable`. Core instead uses `solvability=solvable/ambiguous/unsolvable`, with null answers for the latter two. |

Withheld on the initial solve: private `answer`, `solution`, statement verdicts/solutions, `illustration_request`, requested slots and RAG packets. **Repair caveat:** a Solver-only retry also receives `solver_repair.previous_solver`, its own earlier output, so do not describe every retry as completely fresh. Writer keys and Reviewer answer prose remain withheld. E04, E09, E12.

## Illustrator: field → reason → possible failure

Expected job: realize the supplied mathematics faithfully, without redesigning the question or inventing a missing datum.

| Actual THPT field | Why this context is needed | Constructed failure if absent or misused | Output/check linked to it |
|---|---|---|---|
| `requests[].question_id` | Bind a drawing to its intended question. | A correct graph is attached to another question. | Renderer requires exactly the requested question-ID set and no duplicate drawing binding. |
| `requests[].stem` | Explain what the student is asked and how the visual is referenced. | Labels conflict with the problem text. | Reviewer/Solver compare drawing mathematics against the item. |
| `requests[].description` from `illustration_request` | Supply all coordinates, equations, headers, cells, units and relationships. | “Draw the graph” without a function invites fabricated data. | Composer must give complete mathematical data; Illustrator must preserve it. |
| Added `variation_table_question_ids` when recognized | Select a constrained data representation for variation tables. | A discontinuity is drawn as a continuous branch or one-sided limits are merged. | Structured points/signs/limits are validated and server-rendered as TikZ. |
| Role rules + `output_schema` | Constrain output to supported editable drawing code/data. | Unsupported external files or layout commands break assembly. | Drawing whitelist, one-picture rule and exact coverage; these are not proofs of mathematical or visual correctness. |

Withheld: Writer key/solution, matrix, raw references and unrelated items. Runtime request has **stem + description**, not choices. Core's separate `illustration_view` additionally includes visual specs and choices, with spec hashes. E05, E10, E13.

## Reviewer: field → reason → possible failure

Expected job: verify the candidate and the reasoning, then attribute actionable defects using evidence. It is intentionally more informed than the blind solve.

| Actual THPT field | Why this context is needed | Constructed failure if absent or misused | Output/check linked to it |
|---|---|---|---|
| `matrix=request.model_dump(exclude={rag_evidence})` | Compare the candidate with slots and teacher requirements; this dump also retains other request fields, including `reference_material`. | A correct but out-of-scope question passes a math-only check. | Alignment/requirements findings tied to IDs. |
| `questions=[q.model_dump()]` | Expose student content **and** Writer key/private solution so each can be checked. | A right derivation with a stale Writer key cannot be diagnosed from student text alone. | `target=composer` for defective question, Writer key or Writer solution. |
| `solver=solutions.model_dump()` | Expose the independent result and its reasoning for comparison and recalculation. | A wrong Solver answer is treated as an oracle and damages a correct question. | `target=solver` for faulty solve; `unknown` when attribution is unsupported. |
| `drawings`; `student_latex` | Check visual mathematics, source syntax, answer leaks and how generated content fits the fixed template. | Valid drawing code contains a wrong label, or private answer prose appears in the student paper. | Source/content review; fixed preamble is not a generated-content violation. No rendered-image proof. |
| Optional `rag_scope[qid].source_ids/curriculum_unit_ids/warnings` | Preserve source/scope traceability without adding the full `rag_evidence` mapping. | A question contradicts its requested unit or unresolved warning is overlooked. | Scope findings. Metadata alone does not prove factual grounding. |

Reviewer returns structured findings once. Runtime forces `needs_revision` for unresolved/ambiguous Solver results or mismatches, **without making them proof of writer fault**. Repair selects Composer only if an issue explicitly targets Composer; otherwise it retries Solver. Post-repair agreement alone does not close other content findings, and the final handoff remains `pending_human_review`. E06–E09.

## Global role rules versus student-visible information

| Category | Example | Correct interpretation |
|---|---|---|
| Global role/protocol rules | Return JSON; solve independently; preserve IDs; use exact arithmetic. | Instructions governing the agent's work, separate from the mathematical givens. |
| Legitimate student-visible task | Stem/options, printed shared passage/table, drawing, printed part instructions or permitted formula sheet. | Must remain available when needed; “blind” must not become “underinformed.” |
| Private authoring metacontext | Accepted slot/objective, exemplar with its key, intended positive root, private construction proof. | Useful for authoring/review but cannot supply an omitted student condition. |
| Implementation limitation to disclose | THPT `student_view` is a projection, not a final-PDF image or a dump of the whole template. The common numerical contract also specifies a default tie rule. | Do not claim perfect equality with everything a student sees, or assume every model-side convention is printed. Item/printed-instruction sufficiency still needs checking. |

A field projection removes designated private fields; it cannot prove that a model never put an answer hint inside an allowed `stem` or visual label. The source instructions explicitly ask for leak checks. E02, E04, E06, E12.

## Constructed omitted-condition illustration

**Label on the slide: “Constructed example — not a benchmark item.”**

Private intention: choose the positive solution, `x > 0`, so Writer proposes A.

Printed task: “Solve x² = 9. Choose one answer.” Options include **A: 3** and **B: −3**; the positivity condition is absent.

Student-side check: `3² = 9` and `(−3)² = 9`. Both listed values satisfy the printed equation. A careful blind solve should report ambiguity rather than adopt the hidden preference for A. Reviewer first checks whether a legitimate printed shared instruction already states `x > 0`. If none does, the defect is the missing condition/inadequate single-choice construction. Add the condition or revise the requested answer/options, then solve the revised student task again.

This illustrates how withholding private context **can reveal** an omission. It does not predict that every Solver catches it. An answer mismatch can also result from Solver error, Writer key error, two equivalent options, different rounding, or an unanswerable question; these are possible explanations, not measured frequencies.

## Core and V-ACT differences that must survive editing

| Topic | Core at `dda6666` | Runtime at `3cd28cd` |
|---|---|---|
| Solver packet | Sanitized `exam`, merged `latex_source`, `drawing_source`, identities/hash, `image_manifest=[]`, `inspection_scope=text_and_latex_source`. | THPT question projection + drawings. V-ACT adds bound passages/tables and batch IDs. |
| Reviewer key access | `reviewer_view` contains student view, Solver book, matrix, format and required-visual IDs; **no Composer private key**. | THPT full question records include Writer keys/solutions, alongside Solver results; V-ACT also adds passages. |
| Drawing binding | `visual_id`, `question_id`, `spec_sha256`, revision identity. | THPT drawing binds through `question_id`; variation tables have a structured-data path. |
| Repair | One possible Reviewer-to-Composer callback, then new blind solve and human handoff; no second Reviewer. | THPT Math streaming path has targeted Composer/Solver attribution; the nonstream path uses a section callback. V-ACT has its own adapter; do not assert every runtime uses the Math targeted path. |

## Recommended narration

“Give each role the information its job needs. Composer may use the blueprint and references to build a question and proposed key. Blind Solver gets the student task and required visuals, with the private key hidden. Illustrator turns explicit visual facts into an editable drawing. Reviewer compares the two attempts, checks the constraints and investigates disagreements. Code enforces structure; the teacher inspects the final result.”

This is an information-access design explanation, not evidence that different model families are always necessary, that context separation dominates model choice, or that agreement certifies correctness. No new 2×2 experiment, error rate, batch-size benchmark or small-Composer sufficiency result is established here. Public literature claims remain with [PUBLIC-CLAIM-CHECK.md](PUBLIC-CLAIM-CHECK.md).
