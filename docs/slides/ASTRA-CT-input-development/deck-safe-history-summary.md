# ASTRA: slide-safe history of the adopted input-and-planning subsystem

Date: **1 December 2026. Ready for incremental content integration.**

The input processor and planner were copied intact into ASTRA as a black box (user clarification). Their original development commits are legitimate history of the subsystem ASTRA adopted. The packaged archive identifies source snapshot `4cd3a7dc59329aa9f640bbd213b26859506de1bf`; internal provenance, full commits, paths and dates are in [history-evidence.md](history-evidence.md). The wording below distinguishes module development and historical checks from ASTRA integration or a live application run. It contains no imported application benchmark.

## 1. From mixed teacher files to two independent questions: role and readability

**Connecting description:** After locating Input Processing in the workflow, we must explain what the teacher's files contribute and how reliably their content can be recovered.

A matrix constrains the required questions. A sample paper demonstrates form and style. A knowledge reference supplies content. All three may be PDFs. A native table, a text PDF, a scanned table and a diagram page also demand different reading effort. File extension alone establishes neither a document's role nor its readability.

**The observed pattern:** Teacher inputs differ along two axes: **what the content is for** and **how difficult its useful structure is to recover**. The routed algorithm follows from this observation; the routing rule is not a substitute for stating the pattern.

**History anchor:** The module progressively added explicit read status, per-page quality, addressed matrix requirements and source-policy receipts (E01–E02, H01–H03).

**Conclusion / next question:** Separate role from recoverability. Which structure can we preserve directly, and where is interpretation necessary?

## 2. From an attractive shortcut to a selective reading strategy

**Connecting description:** Giving the entire prompt and all raw files to one LLM looks simple, but leaves several different responsibilities inside one opaque request.

| Material | Risk in one undifferentiated request | Information worth retaining |
| --- | --- | --- |
| Matrix | Counts or addressed requirements become suggestions; grouped headers are flattened. | Question/statement address, topic, level, outcome, type and the constraint's source. |
| Sample paper | Its answers or unrelated topics become assumed requirements. | Form and style examples with their separate role. |
| Reference | Irrelevant material consumes context; scanned formulas or diagrams are mistaken for completely read content. | Selected content, source locator and honest reading coverage. |

**Decision:** “We did not choose ‘send every raw file to one LLM’ as the final input strategy.”

This is a design decision, not a claim that a controlled one-call input benchmark was performed. Describe cost and context pressure as reasons to evaluate selective reading; claim numerical savings only after measuring matched runs.

**History anchor:** The real development evidence is more specific than a generic anti-LLM argument: scanner footer text fooled aggregate PDF quality, matrices lost addressed distinctions, and bounded visual replies could still be partial (E02, H01, H06–H08).

**Conclusion / next question:** Keep recoverable structure with reliable readers; reserve model interpretation for the portions that require it. What should each route return?

## 3. From native text to visual interpretation with explicit coverage

**Connecting description:** The same role may arrive in a readable table or a scan, so the reader must follow the evidence rather than the extension.

Preserve native text and tables where they recover the required structure. Use OCR, visual reading or bounded LLM interpretation where needed. Return both recovered content and its coverage: missing equations, unread figures, incomplete crops and omitted pages remain findings.

**Concrete development episode:** A PDF containing only page images plus repeated scanner footer text could look readable under a whole-document character threshold. The module changed to per-page quality checks that discount repeated marks. Later, contextual rereads improved partial-image coverage without proving that adjacent uploads formed a single page. A visual response could not recover a page that was never rendered.

**History anchor:** E02; H03; H06–H08. A later Word fallback repair made equation loss explicit instead of silently treating plain text as full mathematical fidelity (H12).

**Conclusion / next question:** “Successfully converted” and “completely understood” are separate claims. How do we keep this honest as the input grows?

## 4. From growing files to bounded, reusable task evidence

**Connecting description:** Larger input creates a workload and scope problem before it creates useful knowledge for a question.

Inventory sources and pages. Read bounded portions. Preserve their identities. Checkpoint validated work so a retry does not automatically repeat every successful read. Select only evidence relevant to the teacher's stated scope.

**Concrete development episode:** The module added image batching, bounded waits and resumable checkpoints after several-image intake exceeded its reading budget. All replies could return while some readings remained partial and semantic resolution still failed. PDF windows then expanded page inventory; long summaries were split into bounded chunks. A subsequent whole-book experiment produced a resumable local index, but broad semantic scope remained unresolved. The chosen admission policy was narrowed to smaller inputs and explicit lesson membership.

This is real development history of the adopted subsystem. It supports bounded processing and a deliberate scope reduction, not a claim that ASTRA understands arbitrary books.

**History anchor:** H06–H10; the internal report identifies each implementation and later observation separately.

**Conclusion / next question:** Complete indexing is not complete task understanding. Which recovered content is actually authorized for this exam?

## 5. From extracted words to source-bound, conflict-aware requirements

**Connecting description:** Reading content does not decide whether it belongs in the requested lesson, whether it overrides a constraint, or which question it describes.

Bind selected material to its source and section. Preserve matrix addresses, statement identities, topics, levels, outcomes and shared groups. Keep unambiguous evidence. Quarantine contradictory claims at one address and report the disagreement; a scalar total must not silently restore a rejected claim. Do not replace an unresolved source with unrelated default topics.

**Concrete development episode:** Scope hardening prevented excluded or adjacent content from entering selected packets. Later matrix fixes distinguished a merged umbrella header from independent columns, and a competency-code annotation from a question address. These are failures of meaning and structure even when characters are readable.

**History anchor:** E03–E06, H01–H05 and H13–H15. As a separate ASTRA-side illustration, the native THPT planner later stopped truncating objectives before deduplication because two requirements could share a prefix yet differ in their final instruction (A06). Label this as a separate planner repair if used.

**Conclusion / next question:** Input Processing supplies usable requirements, content and findings; planning assigns them to the exam's cells and source context. How do we validate that handoff?

## 6. The derived route — conceptual summary of supported responsibilities

**Connecting description:** The two-axis pattern and the failure history now motivate an explicit algorithm rather than a feature list.

1. Inventory files and retain source identity and the teacher's designation.
2. Establish each document's logical role using content and task context.
3. Recover native text/table structure where reliable; use bounded OCR/vision/interpretation where needed.
4. Record coverage and extract role-specific requirements or content with the available source locators.
5. Reconcile requested scope, source authority and addressed conflicts; check whether the evidence required for the promised task is usable.
6. Hand off usable requirements, separate form examples, selected source content and findings to planning. If required information remains unresolved, retain a partial candidate and identify the needed recovery, clarification or explicit narrowing before treating that requirement as satisfied. Optional findings may accompany otherwise usable input.

The adopted package includes both input processing and planning. This diagram separates their responsibilities for explanation; it does not assert a new API boundary or a universal automatic classifier.

**Conclusion / next question:** The route should preserve meaning while controlling interpretation work. Evaluation must test both, rather than count only successful file opens.

## Concrete milestones for speaker notes

| Module-development date | What changed | Commit / internal anchor |
| --- | --- | --- |
| 26 September 2026 | Empty or degraded conversion acquired an explicit reason. | `9127f4f0f`, E01 |
| 28 September 2026 | Per-page PDF quality addressed misleading repeated-footer text. | `1db337048`, E02 |
| 30 October 2026 | Reference reading, scope, material assignment and plans became revision/source bound. | `311dda858`, `ce1b13e02`, `ec8d66a98`, `bfb40e35d`, E03–E06 |
| 14–15 November 2026 | Addressed matrix fidelity, source policy, visual reading and source-scope repairs. | H01–H05 |
| 15–16 November 2026 | Batched checkpoints, context rereads, full-page inventory, book indexing and the smaller-input decision. | H06–H10 |
| 20 November 2026 | Word fallback disclosed mathematical loss. | H12 |
| 23–24 November 2026 | Conflicting addresses, grouped headers and competency annotations received specific repairs. | H13–H15 |
| 27 November 2026 | ASTRA packaged/exposed the adopted black-box planner and its callback contract. | A02–A04 |

These are dated development milestones. They are not per-version quality scores or an ASTRA runtime benchmark.

## Worked example — conceptual, not captured ASTRA output

Teacher: “Use Lessons A and B. Follow my matrix, use the sample for style, and keep the reference material within that scope.”

A readable matrix has clear addressed requirements and two contradictory claims for one question. The sample paper has a different topic but a useful grouped-question form. The reference contains relevant lesson text and a partly readable diagram page.

Expected conceptual result: preserve clear addressed requirements; attach the sample only as a form example; select reference content within A and B; retain the diagram's page identity and partial-read finding; retain both alternatives for the disputed address as a conflict. The sample does not broaden the lesson scope, and the unread diagram is not silently marked understood. Planning receives the usable evidence and the unresolved findings.

This is an explanatory contract, not literal JSON returned by the current application. Use meaningful question/statement addresses; do not erase the part or statement identity merely to simplify a figure.

## Evaluation plan — proposed, with no new results claimed

Use public or synthetic matched cases for each role and reading condition: native tables, mixed text and scans, formulas, diagrams, oversized sources, exclusions and contradictory addressed rows. Human-check expected fields and source coverage before comparing approaches.

| Check | Evidence to collect |
| --- | --- |
| Role fidelity | Whether constraints, form examples and knowledge keep their distinct authority. |
| Reading fidelity | Preserved rows, formulas, groups and source/page identities; omissions and partial readings reported honestly. |
| Scope and conflict fidelity | Selected lessons retained; excluded topics absent; disagreements visible rather than first-wins. |
| Plan handoff | Addressed requirements and relevant source content survive the mapping into the plan and generation context. |
| Work and recovery | Calls/tokens, elapsed time and measured cost by condition; valid checkpoint reuse and invalidation when source/recipe changes. |

Compare the direct-prompt baseline and routed approach on the same tasks. Judge fidelity and coverage before claiming economy. An unresolved case is a reported outcome, not automatically a system failure or an automatic permission to guess.

## Integration notes for captions and presenter guidance

- Say **“development of the input-and-planning subsystem adopted by ASTRA”** for the original module history. It is legitimate history; keep its source-bound observation labels.
- The black-box API explicitly separates a matrix from materials. Logical sample/example roles also exist in ASTRA's structured adapter and web upload metadata. Avoid inventing a uniform three-role API or universal automatic classification.
- The visual-capable planner and the narrower web attachment reader are separate entry paths. Packaging and contracts do not alone prove that every attachment control invokes the full route.
- A matrix locator may identify a normalized row rather than an original visual cell. Claim only the available precision.
- Historical blocked preparations, later warning policies, and the wrapper's current missing-cell state have different meanings. A ready plan may still carry source findings.
- Synthetic or replay checks establish their tested preservation/contract behavior. A live model or teacher-quality claim needs its own ASTRA evidence. No live run, comparative savings or accuracy improvement was measured for this research.


## Cross-check comments for the current input draft — 1 December 2026

The three numeric history claims are supported by their module checkpoints. Full direct anchors and proposed notes are in `history-evidence.md`, section 11.

- **Matrix:** `dd331c58d`, `SH12-MATRIX-FIDELITY-20261114.md:3–5,22–27` explicitly records the old eight application items and the revised forty addressed answer units. Preserve those different unit labels; this is not a question-count multiplier or a controlled model benchmark. The prior note saying the eight-item baseline was unpinned is corrected.
- **Images:** `32447b02f`, `INTAKE-WORK-QUEUE-20261115.md:61–82` records the 16 November observation: ten per-image results via four batches, four partial, followed by a resolver timeout and a blocked candidate. Cite this observation as well as implementation commit `3bd166655`.
- **Book:** `3907f8fce`, `BOOK-INTAKE-20261116.md:64–80,90–96` records local indexing of all 199 pages after recovery, but unresolved semantic scope. `29b0ff498`, `SMALL-LESSON-INTAKE-20261116.md:3–9` is the later policy decision to narrow public admission. Index completion is not complete model reading.

**Minimal algorithm note:** Continue when required evidence is usable, carrying optional findings. When required input is unread or unresolved, keep a partial candidate and identify the needed recovery before calling the task fully specified. This is the explanatory sufficiency rule, not a claim that the current runtime universally blocks every unread source: its warning policy and missing-cell blocker have narrower, distinct meanings. In the worked example, a blurred binding matrix value remains unresolved until valid evidence, clarification or an authorized estimate resolves it.

**Presentation placement:** Keep the visible causal story and a single sufficiency decision. A short caption can read “Development records of the input-and-planning subsystem adopted by ASTRA.” Put exact commits, observation dates and the distinction between module checks and live integration in speaker notes.
