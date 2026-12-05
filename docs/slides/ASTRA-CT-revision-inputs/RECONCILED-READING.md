# Reconciled input reading — ASTRA Group1 revision

Date: 1 December 2026. Phase completed: source reread, responsibility split, and peer cross-check. This is a working revision map, not rewritten slide content.

## 1. The files have different roles

| Source | Role in the revision |
| --- | --- |
| `Group1.pptx` — 23 slides, including embedded notes | The ORIGINAL deck to revise. Preserve its problem-growth story and the user's substantive ideas. |
| Three teacher-feedback photographs | Direct correction requirements. Map each comment to its original slide/topic before editing. |
| Original user messages | Authoritative content, decisions, examples, data specification, scope and latest A/B structure. The complete messages are preserved verbatim internally. |
| Six supplied course/project PDFs | Definitions and evaluation expectations. They do not authorize replacing the user's presentation order. |
| `ASTRA_Final_Classroom_EN.pptx` — 23 slides, including notes | NEW evidence/assets only. Its story, selected patterns, four-stage grouping and benchmark order do not replace Group1. |
| Original ASTRA workflow evidence package | Supporting source/context illustrations with their stated provenance. Not a replacement narrative or a new experiment. |
| Other local documents discovered during reading | Supplemental only. They cannot determine the user's intended three opening patterns or override the supplied sources. |

All slide prose and speaker guidance are to be English and ASTRA-specific. Preserve original screenshot pixels; explain their meaning and provenance in English rather than falsifying the capture.

## 2. Who read what and how the readings were checked

- Reader 01 read all original Group1 slides/notes, all three photographs, the introductory CT and assignment PDFs, and the full user-input record. It mapped the actual teacher feedback and checked Reader 02's preservation of the user's requirements.
- Reader 02 read the full user-input record, original slide text, Pattern Recognition and Abstraction PDFs. It distinguished original pattern statements from newly proposed global groupings, then checked Reader 03's functional decomposition and evidence boundaries.
- Reader 03 read both 23-slide decks and their notes, the full user-input record, the Decomposition PDF and feedback photographs. It extracted five native screenshots and the existing synthetic Composer-packet excerpt, then checked Reader 01's feedback-to-evidence mapping.
- The coordinator reread the original messages, both slide-text extractions, feedback photographs, the Thinking and Reasoning PDF, the ASTRA evidence-package overview, relevant native notes and the three cross-checks. Source roles and the original files' fingerprints were verified.

The three detailed reports are `audit-01-original-feedback.md`, `audit-02-user-intent-ct.md`, and `audit-03-evidence-decomposition.md`. Their supplemental proposals are not approved replacements for the user's own wording or decisions.

## 3. The user's required line of thought

### A. Problem Definition

**I. Human Language Problem Statement**

Retain the teacher's practical problem and ASTRA's purpose in 3–4 friendly lines. Show a paired Request → Receive example, not an isolated application description. Preserve the original Chemistry request in the source record; the supplied Mathematics fixture is a separate available illustration, not the observed result of that Chemistry request.

**II. Formal Specification of the Problem**

Use Given …, produce/find …, subject to …. Put INPUT on the left and OUTPUT on the right. Decompose inputs into:

- Teacher/user inputs: request, optional exam matrix and optional reference materials.
- Application inputs: approved corpus, preprocessed passages/question or topic profiles, curriculum metadata, templates and applicable rules.

Define the exam package, constraints and acceptance criteria. Group1 slide 2 already names application knowledge; retain and make that contribution explicit in both the informal and formal views. The missing application rows in the initial written tables must also be supplied. Keep the distinction between generating reviewable work and the teacher's approval decision.

**II.2. Abstraction of the Input/Output**

Show concrete formats/content first, then their logical representation. Separate file containers, semantic content and computational objects. Preserve matrix addresses, question groups, visuals, source identity, question/key links, scoring and review/approval information. Do not erase those relationships by calling every input a natural-language string. Keep the full user-supplied conceptual data specification available rather than replacing it with three example slots.

### B. Computational Thinking — How We Solve the Problem

**I. Pattern Recognition**

Retain three connected patterns and explain their relationship to the user's central idea: exam authoring synthesizes knowledge within relatively stable templates. Pattern sentences describe recurrence in ordinary language, rather than naming a feature or prescribing a system rule.

The original written material contains this exact three-row intake/modeling set:

1. “Teachers reuse standard structures, matrices, or prompts; layouts, question counts, and duration repeat for THPT/V-ACT exams.”
2. “Reference materials and matrices are uploaded in diverse file formats (PDF, DOCX, CSV, TXT, images) and edited frequently.”
3. “Questions use standard formats (MCQ, T/F, short-answer) and multi-question groupings (cloze, passage-based).”

Group1 also contains later local patterns concerning committees, sources, teachers and reuse. The latest outline does not re-enumerate its global trio. Therefore retain these original observations and their contexts; do not silently select a different trio from the NEW deck, a supplemental PDF or a worker's preferred synthesis.

**II. From Pattern to Abstraction**

For each selected original observation, show what information/rules are retained, what is set aside for this purpose, and why. The resulting representations must answer the preceding question and motivate the next functional problem. Keep the useful relationship `E = Φ(T, K; θ)` with plain definitions; a formula alone is not the explanation.

**III. Decomposition**

Preserve the user's latest five functional subproblems and order:

1. **Exam Modeling**
2. **Input Processing**
3. **Exam Planning and Knowledge Retrieval**
4. **Generation and Verification Pipeline**
5. **Product Wrapper — workspace, AI chatbot and supporting teacher workflows**

This is a functional decomposition, not five sequential runtime stages. Exam Modeling supplies shared contracts; the Wrapper supports interaction throughout. Show responsibility, input/output handoff and dependency for each branch. Retain review, editing, revision/key invalidation, approval and export when regrouping the original responsibilities.

## 4. The teacher's feedback becomes localized edits

| Original location/topic | Correction to make when editing resumes |
| --- | --- |
| Opening and original slide 2 | Add the friendly 3–4-line problem, paired example, Given/Find/constraints, and concrete-to-abstract I/O explanation. |
| Original slides 3–5 | Explain the pattern → retained model/rule → functional subproblem links in plain language. Do not rely on CT labels. |
| Original slides 7–8 | Explain why the committee pattern leads to distinct computational tasks and role responsibilities. |
| Original slide 11 | Explain focused Composer context with an understandable relevant-source/constraint packet and a specific example. A UI upload picture is not a captured Composer request. |
| Original slides 19–20 | Connect teacher observations to the actual UI/assistant decision and the correct CT activity. Use suitable interface illustrations; do not claim a literal label correction where the photograph and stored deck differ. |
| Original slide 23 | Use real recurring statements in the pattern cells and understandable steps/examples in the algorithm cells. Preserve the design–do–measure–revise closing. |

The original deck already asks how increasing complexity creates further problems. Preserve those transitions. Benchmarks support a decision at the point where that decision is evaluated; they must not replace the argument leading to it. Keep detailed provenance/measurement caveats in appropriate notes and concise captions so the visible story remains intelligible.

## 5. Evidence extracted and kept separate from the narrative

Five original PNGs from NEW slides 3–6 are in `evidence-assets/`, with source slide, dimensions, hashes and provenance in `manifest.json`. They show setup, draft, question review and PDF-preview surfaces. `evidence-assets-preview.png` is a derived viewing sheet; the five native images are unchanged.

The NEW deck's own notes identify the output screens as a prepared demo fixture, created without model calls. Use them to illustrate the request/result and teacher-review experience, with a concise accurate caption. Do not present them as a measured live-generation run.

The existing scoped Composer packet is preserved as `evidence-assets/composer-scoped-packet-illustration.json`. It is a synthetic source-contract illustration, not a recorded request or application screenshot. Its derivative example and answer A are distinct from the cubic-question fixture and proposed answer B shown in the images.

## 6. Ideas preserved for later, not appended prematurely

- Multi-stage input handling, faithful reading, structure and conflict resolution.
- Diversity through correlated question dimensions and instruction packets; semantic mutation is not merely question/option shuffling.
- LLM augmentation to expand candidate question forms and reduce manual extraction effort, with explicit examples and verification.
- Architecture/model/effort decisions and the sequence of baseline, separated roles, parallelism and bounded repair experiments.
- Chatbot decisions: a finite action library, semantic intent before execution and scenario-informed interpretation; plus workspace, review, revision, reuse and export responsibilities.
- The user's evaluation hierarchy, comparative results, scope choices, full data model and failure cases, retained with their original provenance and status.

These remain attached to their originating subproblem. Their detailed treatment follows the user's continuing guidance; absence from the current opening is not deletion.

## 7. State of the work

Reading, asset extraction and peer cross-checks are complete. No PowerPoint has been edited and no Drive artifact has been replaced during this phase. Both supplied PPTX files retain their original fingerprints. This map records the correction boundary; it is not approval of newly invented patterns, a rewritten deck or new experimental claims.
