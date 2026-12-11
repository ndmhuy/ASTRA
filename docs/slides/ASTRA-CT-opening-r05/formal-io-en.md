# ASTRA opening r05 — Formal specification and I/O abstraction

Owner lane: Formal/IO. English-only ASTRA content. This lane supplies an editable fragment, not an integrated deck.

## Source and evidence boundary

The formal contract below is derived from `../ASTRA-CT-revision-inputs/SOURCE-OF-TRUTH.md`, the complete `VERBATIM-USER-INPUTS.md`, `RECONCILED-READING.md`, and the original Group1 deck's formal-definition and abstraction slides. `ASTRA_Final_Classroom_EN (1).pptx` was read as updated evidence/metadata only; it does not replace Group1's narrative. The supplied benchmark text in `docs/slides/ASTRA-CT-pipeline-development/benchmark-supplied-docx.txt` supplies empirical results for later architecture decisions, not for this schema. The statements in this file are specifications, examples, or design boundaries unless explicitly marked measured.

No benchmark result is claimed for the I/O schema. The schema is a conceptual contract to make the problem testable. A future evaluation may test admission, conversion fidelity, structural validation, and output rendering separately; passing a format check would not by itself prove academic correctness.

## Slide F1 — Given a user request, produce a reviewable exam package

**Purpose.** Make the problem contract visible before discussing patterns or architecture. The user is an exam author or other authorized user; a teacher is one possible example, not the only assumed user.

**Connecting description.** The practical request becomes a formal input/output boundary: users supply intent and optional material, while the application contributes approved knowledge and reusable rules.

**Formal statement.**

> **Given** user/exam-author input `T`, application input `K`, and the resolved constraints `θ`, **produce** a reviewable exam package `E`, **subject to** scope, structure, scoring, content, provenance, and approval requirements.

`T = (prompt, optional matrix, optional reference materials, optional custom rules)`.

`K = (approved corpus, preprocessed passages and question/topic profiles, curriculum metadata, format templates/blueprints, supported validation rules)`.

`θ` is the resolved set of constraints for this request: exam family, section/order, counts, duration, marks, topic/scope, difficulty, grouping and required output fields. A default is not an explicit user value; unresolved or conflicting demands remain review findings until resolved.

`E` contains a student paper, a linked teacher `AnswerKey` with explanations and sources, and review findings. Teacher/user approval is a separate decision after generation and checking; it is not silently folded into `E` as if it were an automatic model result.

**Visual structure.** Two editable input panels sit on the left: `USER / EXAM AUTHOR INPUTS` and `APPLICATION INPUTS`. Both arrows enter a central `ASTRA TRANSFORMATION` panel containing `E = Φ(T, K; θ)`; one arrow leaves it for the right-side `PRODUCE E` package panel. A side note states that the two input origins stay distinct even when both contain exam knowledge.

**Required conditions.** The generated package must preserve the requested scope and applicable blueprint; question and key identities must link; structural and scoring rules must be checked; sources and unresolved findings must remain visible; export and final approval are separate from generation. These are acceptance conditions in the specification, not measured outcomes.

**Takeaway.** ASTRA is a constrained transformation from two input origins into a linked, reviewable package.

**Transition.** To make that contract executable, we must specify the concrete files, content types, and relationships it must preserve.

**Speaker notes / provenance.** User input 9 requires `Given …`, input/output on opposite sides, explicit user versus application inputs, and a later I/O abstraction. SOURCE-OF-TRUTH names the application corpus, preprocessed passages/profiles, curriculum metadata, templates/blueprints and validation rules. Group1 slide 2 supplies the original package goal and acceptance criteria. This slide does not claim that any path is implemented or benchmarked.

## Slide F2 — Concrete files become linked exam objects

**Purpose.** Show concrete input/output forms before generalizing them. A file is a container; its matrix addresses, groups, visuals and source relationships are content that must survive conversion.

**Connecting description.** The same request may arrive as text, a structured matrix, or a reference file. ASTRA therefore needs typed content records rather than one undifferentiated natural-language string.

| Boundary | Supplied concrete forms | What the contract preserves |
| --- | --- | --- |
| User input | Prompt: `string`; optional exam matrix: PDF, DOCX, MD, TXT, CSV, JSON; optional references: curated/uploaded curriculum, sample exams and supplemental PDF, DOCX, CSV, TXT, MD or JSON; initial narrative also mentions images/OCR. | The original request; section/question/statement addresses; counts, duration, scoring, topic and difficulty; source identity, locators, extracted text, figures and any unread/ambiguous portions. OCR (optical character recognition) may supply text but does not certify a diagram or complete reading. |
| Application input | Approved curriculum/exam corpus; preprocessed passages and question/topic profiles; curriculum metadata; format templates/blueprints; supported validation rules. | Approved status, source identity, curriculum scope, reusable item attributes and applicable constraints. These inputs remain distinct from the user's uploaded files. |
| Output views | Student paper: PDF, DOCX, TEX/LaTeX, MD in the original typed table. Teacher key: JSON in that table. Broader prose proposes PDF, DOCX, LaTeX, Markdown, TXT, CSV and JSON views. | A canonical logical exam/key object plus renderable views. The differing proposed lists stay visible; this slide does not claim every route is supported or verified. |

**Takeaway.** Abstraction starts with faithful structure: formats may change, but addresses, groups, visuals, sources and review state cannot disappear.

**Transition.** Once the containers are separated from their meaning, the question and answer-key records make the links and types explicit.

**Speaker notes / provenance.** The file lists and conceptual distinctions reproduce the supplied user data specification. The broader export list is kept separate from the earlier typed output table rather than silently reconciling it. No conversion benchmark is asserted here; fidelity is a proposed evaluation dimension.

## Slide F3 — Question and answer-key records keep the links intact

**Purpose.** Define the conceptual data objects needed to carry a question from source material through student view, checking and teacher review.

**Connecting description.** A student-facing question and a teacher-facing key are different views of one identity. The answer is not safely represented by a loose text string because format, scoring, visuals, evidence and review state affect its meaning.

**Question record (conceptual specification).**

`Question = {format/group: enum, group: pair<enum, array<Question>>, id: int, section: int, topic: string, difficulty: enum, scoring: float, visual: {TikZ: string, asset: string, caption: string} | null, options: map<enum(a,b,c,d), string> | null}`

`format/group` chooses a supported question shape. A group holds related questions such as a cloze or passage-based set. Multiple-choice and true/false options use the supplied `a`–`d` labels; short-answer options are `null` in the original specification. TikZ is source notation for a diagram; `asset` is a visual asset reference; `caption` explains the visual.

**Answer-key record (conceptual specification).**

`AnswerKey = {question_id: int, correct: enum(a,b,c,d) | map<enum(a,b,c,d), boolean> | float | integer | string, explanation: string, blind_solver_agreement: boolean, source_excerpts: array<string>, teacher_approval: boolean}`

The answer type depends on the question shape: one option label for multiple choice, a Boolean per true/false statement, or a numeric/string response for short answer. `blind_solver_agreement` is review evidence, not teacher approval and not a correctness certificate. `source_excerpts` retain the evidence used; they do not prove that every source was fully read. `K` remains reserved for application knowledge, so the linked key is called `AnswerKey` rather than `Key`.

**Linking rule.** The question identity is carried into its key, explanation, evidence and review state. If a question changes, the linked key/review state must be reconsidered; the specification does not assert that every edit changes the correct answer. Versioning and approval are separate state relationships, not extra question text.

**Takeaway.** The I/O contract is an object graph: question, key, evidence and review state remain connected across views.

**Transition.** With those objects defined, we can hide file mechanics while preserving the structure that generation and verification need.

**Speaker notes / provenance.** This is the full conceptual schema supplied in the original user material, expanded only with plain-language definitions. It is not a claim that the current application exposes these exact field names or types. The distinction between conceptual specification and verified implementation is intentional.

## Slide F4 — Abstraction keeps structure while hiding file mechanics

**Purpose.** Explicitly perform the requested concrete-to-abstract I/O step and connect it to the next computational-thinking question.

**Connecting description.** Abstraction removes storage and presentation noise for a chosen purpose; it does not erase information that later affects meaning, checking or approval.

```text
CONCRETE                            LOGICAL REPRESENTATION                         PACKAGE
prompt / PDF / DOCX / image  ───►   Request + SourceContent + Blueprint     ───►   StudentPaper
matrix cells and groups      ───►   addressed slots + Question records       ───►   AnswerKey
figures / captions / sources  ───►   Visual + Evidence + ReviewState          ───►   Findings + approval decision
```

`E = Φ(T, K; θ)` means: `Φ` is the transformation that combines the user request/material `T`, application knowledge `K`, and this request's blueprint/rules `θ` into the package `E`. It is a conceptual mapping, not a provider or runtime API.

**Keep in the abstraction.** User intent and explicit values; matrix addresses and groups; question format/topic/difficulty/score; visual identity; source locators/excerpts; question–key identity; review findings, version relationship and teacher approval state.

**Set aside only for this purpose.** File extension, page layout, school/year cosmetics and transport details when comparing the logical exam model. Keep them available for rendering, provenance or other checks; “set aside” does not mean delete.

**I/O decomposition.** The contract has three explanatory boundaries: (1) intake maps heterogeneous user/app material to structured content; (2) planning maps scope and approved knowledge to constrained slots; (3) generation/checking maps those slots to linked questions, keys, explanations and findings. The product wrapper surrounds all three and carries review/edit/approval decisions back to the affected object. This is functional decomposition, not a claim that all three run as one fixed sequence.

**Proposed evaluation, not a result.** Test each boundary separately: admission and type checks; conversion fidelity for addresses/groups/visuals; source and identity preservation; structural/scoring validation; and render/readback consistency. The supplied pipeline benchmark supports later architecture comparisons, not these I/O measurements.

**Takeaway.** Good abstraction hides file mechanics while keeping every relationship needed to create, verify and approve an exam.

**Transition.** Now that the contract and representation are explicit, pattern recognition can ask what recurs across exam authorship and which rules are reusable.

**Speaker notes / provenance.** The concrete/logical distinction follows the user’s required I/O abstraction and the course Abstraction material. Group1 slide 4 supplies `E = Φ(T, K; θ)` and its keep/abstract-away idea; the current brief requires preserving structured matrices/images rather than flattening all inputs to language. The I/O decomposition is a bounded explanatory model for the five later functions, not a benchmark result.

## Cross-check with neighboring work

No `patterns-abstraction-en.md` or patterns fragment was present in `ASTRA-CT-opening-r05` when this lane was written. The fragment therefore uses only the mandatory opening order and ends at the question “what recurs?”, leaving the three pattern statements and their exact global grouping to the neighboring pattern owner.

## Metadata/design coordination note

The fragment is generated from `/Users/huynguyen/Downloads/astra-ct-template.pptx` through `template_helpers.py`, preserving its 13.333 × 7.5 inch canvas, Cambria title style, Calibri body style, pillar palette, native editable tables and notes. The updated metadata deck `/Users/huynguyen/Downloads/ASTRA_Final_Classroom_EN (1).pptx` was read for source-role and metadata comparison only; its Aptos visual system is not copied into this template-based fragment. The template owner can merge the fragment using the slide titles, numbers and notes without treating the updated deck as the narrative baseline.
