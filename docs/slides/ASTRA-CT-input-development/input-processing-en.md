# ASTRA — Input Processing

Six-slide section draft to follow shared opener **W3, “Input Processing: files to usable evidence.”** Do not show another subproblem-opening slide; fold its restatement into W3's presenter notes. **Input slides 1–3 are the first review batch; slides 4–6 are the follow-on draft.** The shared input/planning subsystem's earlier module history is valid design history because that subsystem was copied into ASTRA intact; it is not, by itself, proof of live ASTRA integration. Worked values are illustrative, not recorded ASTRA output.

## Input slide 1 — Rejecting the one-call shortcut: raw files mix constraints, examples, and knowledge

**Description.** Since the workflow accepts prompts and files, the most obvious shortcut is to send everything to one large language model (LLM). Comparing the files' jobs shows why that is a poor final design.

| Teacher provides | Its job in the exam task | What can go wrong if everything is one undifferentiated input |
| --- | --- | --- |
| Exam matrix | Sets requirements: counts, sections, topics, difficulty, or scoring | Addressed rows and relationships can be flattened or misread; a requirement may be treated as a suggestion. |
| Sample paper | Illustrates style and question forms | Its topics, answers, or accidental defects may be copied as if they were requirements or trusted facts. |
| Reference material | Supports curriculum content and facts | Irrelevant, outdated, or out-of-scope passages can distract from the requested lesson. |

Large or scanned files spend model effort on pages that may not matter. A long prompt can also flatten table rows, formulas, figures, and question groups, or blur whether a passage is a rule, an example, or evidence.

> **Decision:** We do not use “send every raw file to one LLM” as the final input strategy. It confuses input roles, makes faithful reading hard to assess, and spends model effort on material that may not matter.

This is a design comparison, not a claim that the one-LLM shortcut was tested in a controlled ASTRA run.

**Takeaway.** The key distinction is not just which file was uploaded; it is what authority and purpose the teacher gives it.

**Next question.** If file purpose and file readability differ, what should determine how each file is handled?

## Input slide 2 — Recognizing two patterns: content role × processing complexity

**Description.** The previous slide separated constraints, examples, and knowledge. Here that distinction becomes a routing insight: a file's role tells us how its content should be used, while its structure tells us how difficult it is to read.

| Content role ↓ / Processing complexity → | Directly extractable, structured text | Complex layout, scan, or visual content |
| --- | --- | --- |
| **Exam matrix — constrains the paper** | A CSV row can map directly to an addressed requirement. | A scanned table may need layout reading; a blurred cell remains unresolved. |
| **Sample paper — illustrates form** | Text questions can show wording and item types. | Page layout, diagrams, and grouped questions need relationships preserved. |
| **Reference — supports subject knowledge** | Searchable textbook text can provide passages and locators. | Scanned formulas or figures may need text recognition (OCR) or visual interpretation. |

The same file type can serve different roles: a PDF may be a matrix, a sample, or a reference. The same role can also need different reading paths: a text PDF is unlike a scanned PDF. Images often need more interpretation than directly extractable text. **So the extension alone is not a sufficient routing rule.**

**Observed pattern — document role.** Teachers often use matrices to specify exam constraints, sample papers to illustrate question form, and references to support subject knowledge.

**Observed pattern — reading complexity.** Scanned, image-heavy, or layout-rich inputs often need more interpretation than clean, directly extractable text.

**Takeaway.** Classify *what the material means* separately from *how reliably its contents can be recovered*.

**Next question.** What did earlier subsystem development reveal about preserving structure, reading complex files, and judging coverage?

## Input slide 3 — Learning from subsystem history: preserve structure, carry findings, check separately

**Description.** The role/complexity pattern raises a practical question: what happens when real inputs are only partly recoverable or when an index cannot prove scope? The copied input subsystem's development history shows how those cases changed its design.

| Development evidence | Design lesson |
| --- | --- |
| An earlier matrix path retained 8 items; a replay preserved 40 addressed units and surfaced count conflicts. | Preserve row addresses; do not substitute totals for cells. |
| All 10 image replies returned, but 4 were partial and scope resolution timed out. | Carry partial-read findings instead of implying full coverage. |
| A 199-page index completed, but requested scope remained unproven; admission was later narrowed. | Index completion is not semantic coverage. |
| Intake gaps became flags while planning continued from teacher scope; the outer ASTRA wrapper separately blocked missing topic/requirement cells. | A flagged candidate and final structural readiness are distinct decisions. |

**Speaker/source note — not slide copy:** The matrix source is `dd331c58d`; the ten-image observation is recorded in checkpoint `32447b02f` (queue implementation `3bd166655`); indexing/scope evidence is `3907f8fce`, followed by the small-input choice `29b0ff498`. The planning warning policy is `f1e86571c` in adopted snapshot `4cd3a7dc59`; ASTRA's outer missing-cell wrapper is pinned at `7c01e06`. These are module-development and source-bound wrapper records, not a live ASTRA end-to-end result. Details: [history evidence](history-evidence.md), sections 3–8 and section 11/C4.

**Takeaway.** Preserve source evidence and flags through candidate planning; apply the outer structural/readiness policy separately.

**Next question.** How can the role/complexity distinction and these failure lessons become a routed algorithm?

## Input slide 4 — Deriving a routed algorithm: provisional role, suitable reader, explicit provenance

**Description.** The two-axis pattern gives the algorithm its order. First decide what authority the material has; then choose a reading method that fits its recoverable structure.

```mermaid
flowchart TD
  A[Teacher request + files] --> B[Inventory and keep source identity]
  B --> C[Provisional role from teacher designation<br/>+ light inspection of visible content]
  C --> D[Choose reader for structure and readability]
  D --> E[Extract role-specific fields,<br/>source locators and read coverage]
  E --> F[Hand off role-aware requirements,<br/>source content, coverage and findings]
  F --> G[Planning may form a candidate<br/>from teacher scope; preserve unknowns<br/>and label any estimate]
  G -. separate check .-> H[Outer ASTRA check:<br/>missing topic/requirement cells?]
  H --> I[Structural/readiness status<br/>under the wrapper policy]
```

1. **Inventory:** keep each file's identity and the teacher's designation or upload category.
2. **Assign a provisional role:** combine the teacher's designation with a light inspection of visible content cues (such as headings or table shape). If these disagree, keep the role uncertain rather than guessing.
3. **Choose the reader:** use recoverability and structure to choose deterministic parsing, OCR (optical character recognition), layout-aware reading, or bounded vision/LLM interpretation. If the role is still uncertain, use role-neutral extraction until it is resolved.
4. **Extract by role:** retain matrix addresses and constraints, sample features as examples, and reference passages with source/page locators and read coverage.
5. **Hand off findings:** planning may receive role-aware requirements, source content, read coverage and unresolved findings to construct a candidate from the teacher's settled scope. Intake gaps do not automatically block synthesis.
6. **Keep values distinct:** an unread or conflicting file value stays unknown. If planning supplies an estimate, label its value, basis and provisional status; never present it as recovered source content.
7. **Check separately:** at the recorded ASTRA wrapper pin, the outer status blocks only missing topic/requirement cells (`mas_unfilled_cells`). Keep this structural/readiness rule distinct from intake findings; it is not a blanket proof that every source was fully read.

**Takeaway.** Planning may build a flagged candidate from usable teacher scope; source unknowns and plan estimates stay distinct, and outer readiness checks remain separate.

**Next question.** What would this routing produce for one teacher request with mixed input files?

## Input slide 5 — Working the route: mixed files → separated exam requirements and evidence

**Description.** This example applies the algorithm to one request. It shows why the matrix, sample, and reference remain separate even after their useful content is structured.

**Illustrative teacher request:** “Create a 12-question upper-secondary Chemistry exam on organic chemistry. Follow the attached matrix, use the sample for style, and keep the questions within the reference chapter.”

| Input | Classified role | Illustrative reading outcome |
| --- | --- | --- |
| Scanned matrix, page 2 | Requirement | 12 items and clear addressed rows are recovered; the difficulty cell for Q08 is blurred. |
| Searchable sample-paper PDF | Example | Multiple-choice form and a grouped question are recorded with page locators, not copied as content requirements. |
| Searchable reference chapter | Knowledge evidence | Relevant organic-chemistry passages are selected with source and page locators. |

**Conceptual structured result — not observed ASTRA output:**

```yaml
exam_requirements:
  subject: Chemistry
  scope: organic chemistry
  total_questions: 12
  item_constraints:
    - {address: Q01, topic: ..., source: matrix, status: clear}
    - {address: Q08, topic: ..., source: matrix, difficulty_value: unknown}
candidate_plan:
  item_estimates:
    - {address: Q08, difficulty: medium, basis: teacher_scope, status: illustrative_provisional_estimate}
style_examples:
  - {feature: multiple-choice form, source: sample-paper, page: 1}
  - {feature: grouped-question layout, source: sample-paper, page: 3}
knowledge_evidence:
  - {excerpt: ..., source: reference-chapter, page: 12}
read_coverage:
  matrix: partial (Q08 difficulty unread)
  sample: complete
  reference: selected excerpt with source locator
unresolved:
  - {field: matrix Q08 difficulty, status: unread, source_value: unknown}
status:
  candidate: formed_with_finding
  source_requirement_satisfied: false
  outer_readiness_check: separate
```

The matrix supplies the requirement; the sample supplies an example; the reference supplies subject evidence. The blurred matrix cell remains **unknown**. For illustration, if planning proposes “medium” from teacher scope, that is a provisional estimate, not a recovered matrix value or a claim about current ASTRA output. If the teacher requires that exact value, the candidate still does not satisfy the requirement until valid evidence, clarification, or an explicitly permitted estimate resolves it. A candidate may still be formed with the finding attached; the outer structural check is separate and does not certify every source value.

**Takeaway.** A useful handoff is not one flattened prompt: it is structured requirements plus separately sourced examples and knowledge, with uncertainty attached.

**Next question.** How can we tell whether this routing is accurate, economical, and safe enough to use?

## Input slide 6 — Evaluating the route: measure faithful reading before claiming a benefit

**Description.** The design makes predictions, not results. This slide turns them into a fair evaluation that tests both axes and checks the handoff to exam planning.

| Evaluation slice | Compare or inspect | Evidence to collect |
| --- | --- | --- |
| Role fidelity | Matrix vs sample vs reference, including the same PDF type used in different roles | Whether constraints, examples, and facts remain in their correct buckets; role-confusion errors. |
| Reading complexity | Native text, structured tables, scans, formulas, figures, and partial/blurred pages | Field/row recovery against a human-checked reference; completeness and explicit partial-read rate. |
| Routing choice | Deterministic extraction vs OCR/layout reading vs bounded vision/LLM assistance | Accuracy by content type, unresolved cases, model calls/tokens, elapsed time, and estimated cost. |
| Handoff quality | Structured packet against the teacher request and source files | Required constraints preserved, source locators retained, conflicts surfaced, and unsupported facts not introduced. |
| Candidate provenance | A required source value is unread, missing, or conflicting while planning can still form a candidate | Unknown source value stays explicit; any estimate has a separate value, basis and provisional label. |
| Outer structural/readiness check | Candidate plan has missing topic or requirement cells | Verify the adopted wrapper's separate missing-cell behavior; do not generalize it to every source-read gap. |
| Desired evidence sufficiency (proposal only) | Compare original teacher task with the candidate and all findings | Evaluate whether a future policy should distinguish a flag-bearing candidate from one fit to claim every requested source requirement is satisfied. This is a proposal, not the current universal gate. |

Use held-out files and human-checked expected fields; report results by role and reading condition, not only one overall score. Include intentionally ambiguous inputs to verify that the system reports uncertainty instead of filling gaps. Compare cost and time only after minimum fidelity and coverage are met.

> **Evidence status:** prior module tests and replays support specific design decisions at their recorded boundaries. The adopted wrapper snapshot supplies a separate missing-topic/requirement-cell check. Neither establishes that every source was fully read or proves a live end-to-end performance gain.

**Takeaway.** The route is successful only if it preserves each file's job and content while making uncertainty and reading cost visible.

**Next question.** Once inputs are reliable enough, how should the plan combine teacher constraints with the selected knowledge to create questions?

## Integration handoff — not slide copy

Cross-check against `workflow-decomposition-en.md`: W2/W3's handoff of requirements, source content, read coverage and unresolved findings to planning is compatible with the adopted module policy, where intake gaps can be flags and synthesis can continue from teacher scope. Clarify in notes that this may be a candidate with findings, not proof of complete source reading; distinguish unknown source values from planner estimates. Keep the outer ASTRA missing-topic/requirement-cell check separate. Do not impose a universal input-read blocker. W3 remains the shared opener; do not repeat this section's restatement as a second slide.
