# ASTRA audit 02 — User intent and the computational-thinking chain

Date: 1 December 2026. Scope: source reading and narrative audit. This document traces the requested opening and its functional decomposition; it does not prescribe a replacement deck or expand the feature scope.

## 1. Evidence and authority

| Source actually read | Authority and use in this audit |
| --- | --- |
| [VERBATIM-USER-INPUTS.md](VERBATIM-USER-INPUTS.md), complete: all 56,869 characters / 1,075 lines | Primary record of the user's inputs. Input 9 owns the latest A/B sequence and five functions; input 10 identifies Group1 as the original deck. Input 1 contains the original data tables, local pattern tables, decisions and later ideas. The complete record, rather than its summary, is the basis of the pattern map below. |
| [SOURCE-OF-TRUTH.md](SOURCE-OF-TRUTH.md), complete | Current source hierarchy, phase limits and summary of the corrections. Read together with the verbatim record, not as a substitute for it. |
| [Group1-extracted.md](Group1-extracted.md), all 23 slides | Records the original proposal's substance and reasoning. Slide numbers below refer to this extraction. Group1 remains the baseline. |
| `/Users/huynguyen/Downloads/Slide04-Mastering_Pattern_Recognition (2).pdf`, all 11 PDF pages | Actual course source for pattern recognition. Pages 2–4 define the concept and techniques; page 7 relates the four pillars. |
| `/Users/huynguyen/Downloads/Slide05-Mastering_Abstraction (1).pdf`, all 9 PDF pages | Actual course source for abstraction. Pages 2–4 distinguish filtering, generalization, functional, data and layered abstraction; page 6 shows that retained attributes depend on purpose. |
| `/Users/huynguyen/Downloads/Tong-hop-noi-dung-lam-slide.pdf`, only the pages containing §§5.2–5.3 | **Supplemental, not user-provided authority.** The complete verbatim record names the five course PDFs and a virtual-assistant PDF at input 1, line 470, but does not name this `Tong-hop` file. I found and read it as an additional local reference because it contains a three-family summary; it cannot resolve which three patterns the user intended. |

The numbered course copies were preferred. A SHA-256 is a fingerprint of file contents: all three local Pattern Recognition copies have fingerprint `223b0fed0a630d111976430ed29fe4ade7239e5296ce66ad21cc68f528d721f3`; both Abstraction copies have fingerprint `febb3ce7906d5c2b24377f910b945833462053abb76a7020d65aae8f6f18b665`. Thus the numbered copies are byte-identical to their unnumbered counterparts. The verbatim record read for this audit has fingerprint `b7b5bcfb505696fd571a8e461e4c29d71fb8090b61249fcc0e250a7c320dec17`.

The supplied newer deck is an evidence/asset source, not authority to replace Group1. Previous generated decks do not own the narrative. The teacher photographs were not independently inspected for this audit; requirements attributed to the latest correction come from user inputs 9–10 and SOURCE-OF-TRUTH. No implementation or benchmark verification is claimed here. The `Tong-hop` file is retained only as supplemental context because it is not named in the original user material; it does not determine the user's three global patterns and is not used to select them below.

## 2. The complete required A/B order and why it matters

Computational thinking (CT) supplies the reasoning methods. The required progression is **human problem → formal contract → concrete-to-abstract I/O → recurring patterns → derived abstractions → functional subproblems**. Input/output (I/O) means the information entering and leaving the computation. This progression must remain visible even though the four CT pillars recur later.

| Required position | Purpose and conclusion | Why this raises the next question |
| --- | --- | --- |
| **A. Problem Definition — I. Human Language Problem Statement** | In 3–4 friendly lines, identify the teacher's problem, ASTRA's task, both sources of input, and the exam package. Pair a concrete request with what the teacher receives. | Once the audience understands the purpose, it needs an exact account of what is given, what is produced, and what counts as acceptable. |
| **A.II. Formal Specification of the Problem** | State “Given …, produce …, subject to …”. Put INPUT on the left and OUTPUT on the right. Separate teacher/user inputs from application inputs and define the other objects. This separates sources of responsibility before discussing an implementation. | Named inputs and outputs remain vague until the audience can see their actual forms and how a computer represents them. |
| **A.II.2. Abstraction of the Input/Output** | Start with actual file/content forms, then derive records, relationships, types and constraints. Preserve meaningful matrix structure and visual content. | Once the data is understandable, ask what repeats across different requests and exams, rather than treating every case as unrelated. |
| **B. Computational Thinking — I. Pattern Recognition** | Present three related patterns as ordinary sentences. The central idea is that exam authoring synthesizes knowledge within relatively stable templates. The exact trio remains a source-reconciliation decision. | A repeated characteristic is an observation. Ask which fields and rules make that characteristic reusable. |
| **B.II. From Pattern to Abstraction** | For each pattern, explicitly derive what to retain, what to ignore for this purpose, and why. | Once the reusable objects and rules are known, ask which distinct functions must transform the given inputs into the required result. |
| **B.III. Decomposition** | Derive the five named functional subproblems below, including their connections. | Each function then raises its own design question, to be developed under the user's later guidance. Roles, algorithms and experiments can answer those questions later. |

The course Pattern Recognition PDF, page 7, illustrates decomposition followed by recognition, abstraction and algorithm design. That is an explanation of how the pillars cooperate, not a reason to reverse the user's requested presentation order. Here the I/O separation already provides a small initial decomposition; B.III then develops the larger functional decomposition. Algorithmic design remains relevant later, without being inserted as an extra opening section.

### A.I — The problem in human language

The following four-line wording is an illustrative restatement of the recorded intent:

> Teachers need accurate exams that match their chosen curriculum, difficulty and format, but writing and checking them takes time and AI can make mistakes.
> The teacher provides a request and, optionally, an exam matrix or reference materials.
> ASTRA combines these with approved curriculum and exam data to draft a student paper, an answer key and step-by-step explanations.
> ASTRA presents checks and review flags so the teacher can decide whether to approve the package for use.

**Paired example, preserving the user's own subject/scope example:** Request, translated from input 1: “THPT Chemistry, organic chemistry only.” → Receive, illustrating the required result: a student paper restricted to that content, the corresponding teacher key with worked explanations, and any review flags, under the exam constraints established for the request. The user left the original example's output unfinished. This receive-side description fills the conceptual illustration from the stated output requirements; it is not an observed application response.

**Conclusion:** the task is to produce a usable exam package for teacher review. **Next question:** what precisely enters that task, and what must the package contain?

### A.II — A formal contract with two sources of input

**Given** teacher/user input `T = (prompt, optional matrix, optional references)` and application input `K = (approved corpus, preprocessed passages and question/topic profiles, curriculum metadata, format templates, validation rules)`, **produce** a draft exam package `E` containing the student paper, linked answers and explanations, and review findings, **subject to** the selected scope, blueprint, scoring, format, content-correctness and teacher-usability requirements.

Group1 slide 4 already expresses this as `E = Φ(T, K; θ)`. Here `Φ` names the overall transformation, not a particular model call; `θ` is the resolved blueprint and constraints for this exam, obtained from teacher requirements and applicable application templates. A blueprint is the specification of sections, item types, counts, coverage, difficulty and scoring that drafting and checking share. It is not another name for the finished paper.

```text
INPUT                                                    OUTPUT
Teacher/user: prompt, matrix?, references?  ─┐
                                           ├─ ASTRA ──► Draft exam package
Application: approved data, profiles,       │            • Student paper
             templates, metadata, rules ────┘            • Teacher key + explanations
                                                        • Review findings
                                                               │
                                                        Teacher reviews
                                                               │
                                                        Approval decision
```

The teacher supplies requested scope and constraints; the application supplies reusable knowledge and supported rules. A teacher-uploaded reference and an application corpus passage may have similar content, but their origin remains distinct. Supplying a file does not itself make it an approved corpus item. A template default is also distinct from an explicit teacher requirement.

The application generates the draft and reports review evidence. The teacher supplies approval. An agreement check between generated answers is review evidence, not teacher approval or a guarantee of correctness. This preserves Group1 slides 2, 15–16 and the current correction's distinction between generation and final approval.

**Scope to preserve:** the proposal names THPT Mathematics, Physics, Chemistry, Biology, History, Geography and English, plus V-ACT's 120-question combination of Vietnamese, English, Mathematics, logic, data analysis and scientific reasoning. The stated rationale is standardized, demanded exam formats. Literature is outside the chosen multiple-choice focus; Informatics, Technology and Economics/Law were excluded for limited reference/sample material. These are the project's scope choices, not claims about what those subjects can support.

**Conclusion:** the contract separates teacher intent, application resources, exam constraints and the result. **Next question:** how are their concrete files and content represented without losing information?

### A.II.2 — Concrete forms first, computational objects second

| Concrete input or output | Generalized representation to explain | Information that must survive |
| --- | --- | --- |
| A typed teacher prompt | A string plus interpreted request fields | Original instruction, subject/scope, requested difficulty and custom rules. Interpretation must remain distinguishable from the teacher's own words. |
| An optional matrix in PDF, DOCX, Markdown, text, CSV or JSON | Addressed rows/cells and constraints, where those structures are present | Section/question/statement relationships; counts, duration, scoring, topic and difficulty. Flattening a table into prose can erase which demand belongs to which item. |
| Optional references in those formats, with images/OCR also mentioned in the initial narrative | Source-content records containing relevant text, structure, visual assets and source locators | Formulas, figures, captions and the relationship between a source and the content used. OCR means recognizing text from an image; recognized words alone need not represent a diagram or its full meaning. |
| Application corpus, profiles, templates and metadata | Approved knowledge records, reusable question/topic attributes and blueprint rules | Source identity and approved status, curriculum scope, recurring question features and constraints. These inputs must be visible alongside teacher files. |
| A student paper, initially listed as PDF/DOCX/TEX/Markdown | An ordered exam object containing sections/groups and questions | Stems, visuals and response space; the same question identity used by the teacher key. |
| A teacher key, initially listed as JSON, plus worked explanations and review signals | Answer records linked to questions, review records and a separate teacher decision | Answers and step-by-step explanations for every question, associated visuals and sources, check results, and approval state. |

This is **data abstraction**: separating the logical information from its storage or display form (Abstraction course PDF, page 4). PDF is a container; natural-language text, a matrix and a visual are different kinds of content within containers. The explanation must show both levels rather than calling every input a string.

The original typed specification should remain available as the detailed form of that model:

- **Question structure:** format/group enumeration; a group as `pair<enum, array<question>>`; integer question ID and section; string topic; difficulty enumeration; floating-point score; a nullable visual object `{TikZ: string, asset: string, caption: string}`; and options indexed by `a`–`d` for multiple-choice or true/false items, with no option map for short answers. An enumeration means a choice from defined labels. TikZ is source notation for drawing figures.
- **Answer structure:** the same question ID; a selected `a`–`d` label for multiple choice; an `a`–`d` Boolean map for true/false; a number or string for a short answer; an explanation string; a blind-solver agreement Boolean; source excerpts as strings; and a teacher-approval Boolean. A blind solver solves without seeing the proposed key; a Boolean records yes/no.

These are the user's conceptual types, not a claim that a particular runtime interface implements them. Do not silently standardize away remaining details: the meaning of `format` versus `group`, the identity scope of question IDs, and the relationship of a true/false option's text to its Boolean answer still need a precise explanation. A typed stem/content field and response space are also needed to explain the promised student paper, although the enumerated original field list does not explicitly name them. Identify that modeling gap instead of presenting a newly completed schema as the user's original.

The opening export list is PDF, DOCX, LaTeX, Markdown and JSON. The typed table instead names student files as PDF/DOCX/TEX/Markdown and the key as JSON; input 1's later Review and Export discussion additionally names TXT and CSV. Keep these different lists visible by distinguishing **canonical exam/key data** from **rendered views**, without deciding new export scope here. Do not infer that every object has every export format, or that any proposed route has been verified.

The original intake abstraction says to normalize files into an exam matrix and text corpus and to disregard surface subject labels once slots are defined. Preserve the intended reusable representation while stating its boundary: text extraction does not make a figure or matrix relationship dispensable, and a uniform schema still needs subject-specific knowledge and validation rules. Its further claim that questions become independent does not follow for shared passages or grouped questions. Keep grouping/dependencies in the model; justify any parallel execution later rather than deriving it from schema uniformity alone.

School/year identifiers and cosmetic choices may be ignored when comparing structural patterns (Group1 slide 4); they need not be discarded from documents. Likewise, exact wording may be irrelevant to a blueprint comparison while remaining essential to solving a question. Abstraction is purpose-dependent, as illustrated by the course's two different models of a car on page 6.

**Conclusion:** different physical forms can contribute to shared logical objects without erasing relationships or visuals. **Next question:** which recurring characteristics justify those objects and rules across exams?

## 3. B.I — Original patterns and the unresolved three-pattern opening

**Do not select a global trio on the user's behalf.** Input 9 asks for “3 patterns” and states their relationship in broad terms: exam authoring synthesizes knowledge within relatively stable templates. It does not name the three. Input 1 contains several local **pattern → consequence → solution** tables and additional patterns in prose. A table row is not automatically one of the three global patterns, and its proposed solution is not itself the observed pattern.

The following map preserves the original English observation wording. The IDs are references within this audit, not new names assigned by the user. All rows come from [user input 1](VERBATIM-USER-INPUTS.md#user-input-1), in the named subsections; their line locations distinguish them from later proposals.

### Exact provenance: the original three-row table versus broader candidates

The **original three-row input pattern table** is the contiguous table under “INPUT INTAKE AND EXAM MODELING” in the verbatim record: its three rows are **I1, I2 and I3** below. This is an exact source grouping, not a decision that these are the three global patterns requested later. The row labels “What is the pattern?”, “Consequence of this pattern?” and “Solution?” belong to that local table; only the quoted observation in each row is the pattern.

| Original three-row table row | Exact source location | What it can contribute to a broader chain |
| --- | --- | --- |
| I1 | Input 1, “INPUT INTAKE AND EXAM MODELING”, original pattern table, first row; verbatim line 654 | Stable exam structures and teacher request variation. |
| I2 | Same table, second row; verbatim line 657 | Heterogeneous files and the need to preserve content during intake. |
| I3 | Same table, third row; verbatim line 660 | Standard item/group forms and a shared question representation. |

The **broader three-pattern candidates** are not another user-authored three-row table. They are possible ways to assemble observations scattered across the full record into the required global opening. The following alternatives make the ambiguity reviewable without selecting one:

| Candidate global grouping (unapproved) | Source observations mapped into it | Why it is plausible / what remains uncertain |
| --- | --- | --- |
| **C-A: request → template → question synthesis** | W1 (chat commands and state); I1 (recurring exam structure); the mutation/augmentation discussion in input 1 (teacher experience, context, reasoning operation, forward/inverse or changed-viewpoint transformations) | Gives the cleanest “teacher intent becomes a structured exam, then knowledge becomes a new question” chain. The mutation material is explicitly a later design discussion, so the user may not intend it as an opening pattern. |
| **C-B: input form → source structure → exam construction** | I2 (diverse files); R1 (passage/question boundaries); I1 + I3 (sections, item types and groups) | Closely follows the intake/retrieval reasoning and can derive concrete data abstractions. It may be too input-centric for the user's central statement that authoring synthesizes knowledge within templates. |
| **C-C: exam template → item/cognitive form → teacher workflow** | I1 (repeating layout/count/duration); I3 plus the generation role-separation observation (question types and distinct drafting/solving/auditing tasks); V1/V2/W1 (views, edits, linked keys and stateful commands) | Connects the engine to the product wrapper and preserves the Group1 committee/teacher-workflow story. It combines different abstraction levels, so it may be a decomposition of the product rather than three peer patterns. |

These are **candidate chains**, not three approved patterns. In particular, I1–I3 are the only exact three-row pattern table found in the verbatim record; C-A through C-C are audit mappings across separate passages. A later decision may select a different grouping or retain I1–I3 while treating the scattered observations as local patterns. The audit must not convert adjacency, usefulness or the supplemental `Tong-hop` summary into user intent.

| Audit ID / source | Original pattern wording | Original consequence/solution and possible place in the larger chain |
| --- | --- | --- |
| **I1 — Input Intake and Exam Modeling, line 654** | “Teachers reuse standard structures, matrices, or prompts; layouts, question counts, and duration repeat for THPT/V-ACT exams.” | The original consequence is predictable exam structure with varied teacher input methods; the proposed response is template, detailed-form and chatbot-guided setup. This supplies structural recurrence and helps connect varied requests to a stable exam specification. It does not establish one common template for all exam families. |
| **I2 — same subsection, line 657** | “Reference materials and matrices are uploaded in diverse file formats (PDF, DOCX, CSV, TXT, images) and edited frequently.” | The original consequence is the need to parse without losing information or disrupting generation; the proposed response is validation, OCR, parsing and file controls. This establishes the heterogeneous-input problem before normalization, not a measured guarantee of lossless reading. |
| **I3 — same subsection, line 660** | “Questions use standard formats (MCQ, T/F, short-answer) and multi-question groupings (cloze, passage-based).” | The original consequence is a standardized schema across subjects; the proposed response is uniform question modeling for modular generation and checking. This supplies the item/group structure inside the exam template. MCQ means multiple choice; T/F means true/false. |
| **R1 — Knowledge Retrieval from Reference Materials, line 686** | “In real-world curriculum documents and sample exams, passages and questions generally have explicit structural boundaries.” | The original consequence is that fixed-size chunks can split meaningful units; the proposed response is context-aware passage splitting. This explains why relevant knowledge must retain its original boundaries before it supports synthesis. |
| **V1 — Review and Export, line 738** | “A teacher usually doesn’t just have the exam paper. They also have the exam files, with/without keys for editing, and the exam papers, with/without keys for grading” | The original consequence is that displaying a final product alone is insufficient; proposed responses include student/key/print views and question review/editing. This connects the abstract package to the teacher's different uses, not just one rendered file. |
| **V2 — same subsection, line 741** | “When a question is modified, its respective answer key usually becomes unusable.” | The original consequence is that unchecked edits may introduce errors; the proposed response is revision tracking and invalidating approval until rechecking. This supplies the dependency between a question version, its key and review state. The design implication is to reassess the linked key, not to assert that every textual edit necessarily changes the correct answer. |
| **W1 — Workspace, and Chat V3 Orchestration, line 774** | “When a teacher types Vietnamese commands in the chat pane, accidental edits, unconfirmed commands, or mismatched form inputs usually happen.” | The original consequence is unintended changes or inconsistent settings; proposed responses map intent to actions, synchronize settings, confirm writes and explain outcomes. This connects interpretation to stateful teacher workflows. Its frequency is a user-supplied observation, not an independently measured teacher population. |

Other original observations must remain available at their own level. The generation section says drafting, illustration, independent solving and auditing are distinct cognitive tasks; Group1 slide 7 makes the committee analogy. The mutation discussion says teachers draw on experience, context and content rather than only samples; the augmentation discussion describes forward/inverse questions and changed viewpoints. The chatbot discussion distinguishes many expressions from finitely many supported actions, and meaning from execution. These are later reasoning resources, not permission to replace the opening trio with roles, features or three newly invented slogans.

**Possible readings, still unresolved:** “three patterns” could refer to I1–I3, the three observations in the original intake/modeling table, now promoted to the opening. It could instead refer to three broader observations assembled across the user's local analyses. The full record does not explicitly identify either reading as the final choice. The fact that I1–I3 are adjacent does not authorize their selection; neither does the committee analogy's prominence in Group1. The user's final wording and the boundary between global and local patterns remain open.

A **possible relationship chain**, without claiming that its steps are the chosen three, is:

```text
Varied teacher requests and files (I1, I2, W1)
        ↓ must be interpreted without losing their demands
Recurring exam sections, item types and groups (I1, I3)
        + relevant knowledge with intact source boundaries (R1)
        ↓ constrain the synthesis of new questions
Drafting, independent solving and error review (original role reasoning)
        ↓ produce a package with linked questions, keys and findings
Teacher-specific views, edits and approval (V1, V2, W1)
```

This makes the user's central idea legible: **the template constrains organization; selected knowledge supplies content; authoring synthesizes that knowledge into questions; checking and teacher review determine whether the result is usable**. Stable structure does not mean repeated wording, identical knowledge scope, or an immutable question count across requests. The current task is to preserve this relationship while leaving the exact three-pattern grouping undecided.

The course defines pattern recognition as finding similarities, shared properties, repetitions or trends (Pattern Recognition PDF, page 2). Its feature extraction, grouping and template-matching techniques (pages 3–4) can explain particular observations. A finalized opening pattern should be an ordinary sentence, normally subject + frequency + verb + object, as the user requested. Technique names and CT labels alone do not supply the observation or its evidence. No empirical frequency is established by this audit.

**Conclusion:** the original observations and their possible links can be traced; the exact global trio cannot yet be asserted. **Next question:** which fields, rules and boundaries follow from those observations regardless of the final grouping?

## 4. B.II — Map original observations to abstractions

This section traces the original reasoning resources rather than pretending that three globally chosen patterns already exist. Once the trio is settled, the opening can select the corresponding derivations without losing the remaining local patterns.

| Original observation(s) | Retain as fields, rules or contracts | Ignore for this particular purpose | Why this abstraction is useful, and the question it raises |
| --- | --- | --- | --- |
| **I1 and I3: recurring structures, item types and groups** | Exam-family/template identity; ordered sections/groups; question type; per-exam counts, marks, duration, scope and difficulty targets. Keep fixed rules separate from configurable values. | Past stems, school/year labels and cosmetic layout when comparing exam structure. | Generalizes particular papers into an exam model and parameterized blueprint (Abstraction PDF, page 3). **How do we model one coherent exam and its constraints?** |
| **I2: heterogeneous files and edits** | Logical matrix cells/addresses, extracted source content, original instructions, figures and their relationships, plus the meaning of changes. | File encoding and incidental presentation once the relevant content and structure are preserved. | Separates logical information from its storage form; normalization is not synonymous with flattening everything to text. **How can input processing populate the model faithfully?** |
| **R1: meaningful source boundaries** | Passage/question boundaries, relevant context and source locators inside a source-content representation. | Arbitrary fixed-length divisions when they cut a meaningful unit. | Gives retrieval a logical unit to select, rather than only a length of text. **Which source units support each requested exam slot?** |
| **Original synthesis/mutation observations** | The related topic, real-world context and reasoning operation used to describe a question family, with compatible combinations. | Incidental wording when identifying a reusable family, while retaining actual wording for solving a generated instance. | Explains what reusable knowledge/question attributes may guide synthesis. The later mutation and augmentation decisions still need their own examples and evidence. **How can a new item respect those attributes without merely copying a sample?** |
| **Original separation of cognitive tasks** | Each responsibility's goal, required inputs, output and check boundary; keep independent solving separate from access to a proposed key. | The implementation details hidden behind a function's interface, not the evidence needed to evaluate its result. | Functional abstraction specifies what a role/function does before choosing its internal process (Abstraction PDF, page 3; Group1 slide 9). **How do drafting and checking connect without dependent self-checking?** |
| **V1 and V2: several teacher views; edited questions affect linked keys** | A canonical package with question/key identity, version relationship, review findings and a distinct teacher decision, from which the relevant views can be produced. | View-specific rendering details when reasoning about underlying content; detailed internal traces when showing an understandable review signal, while keeping evidence available. | Separates content, display and review state without treating a stale key as current. **How does the teacher understand and complete review and delivery?** |
| **W1 and the later chatbot decisions: varied language, intent and valid actions** | Semantic intent, current task state and the supported action/interface appropriate to it; distinguish looking up, checking, explaining, editing and preserving an answer. | Surface wording once its meaning is captured, not negation, permission or the difference between reading and changing. | Gives different expressions a shared logical representation while preserving different goals. **How can the wrapper guide the teacher and execute the intended workflow?** |

The I/O abstraction in A.II.2 makes one problem instance representable. B.II explains which aspects generalize across instances and why. The course's context-dependent entity example (Abstraction PDF, page 6) supports being explicit about purpose: details ignored for blueprint comparison may remain essential for content correctness or publication. The original corpus/text normalization and subject-label statements should be explained with that boundary, not erased or read as permission to discard semantics.

**Conclusion:** the source observations motivate request, exam, source-content, question/key and review/action representations. **Next question:** which functions must connect those representations to satisfy the original task?

## 5. B.III — Derive the five functional subproblems

The five headings below are user input 9's required decomposition. Its grouping supersedes the earlier five-component list and five-stage workflow in input 1 without deleting their responsibilities. They are functions with inputs and outputs, not a list of screens or agent names. “Planning” here means assigning the requested scope and constraints to exam parts/items before drafting; “retrieval” means selecting relevant source material with its origin retained.

| Functional subproblem | Derivation from the preceding reasoning | Input → output boundary | Why it raises the next question |
| --- | --- | --- | --- |
| **1. Exam Modeling** | I1 and I3 require a reusable exam/blueprint model; the formal output requires linked questions, answers, explanations and review information. Define what an exam is before choosing how to produce it. | Format rules and requested constraints → a coherent exam/blueprint model, question/key relationships and acceptance criteria. | Once the target objects are clear, **how can heterogeneous teacher input populate them faithfully?** |
| **2. Input Processing** | I1, I2 and the concrete I/O specification require interpretation of prompts, matrices, documents and visuals while preserving their relationships and disagreements. | Teacher inputs plus relevant application metadata → interpreted requirements, structured source content, constraints and visible unresolved findings. | Readable inputs alone do not decide what belongs in each slot. **How do we turn them into a plan and select supporting knowledge?** |
| **3. Exam Planning and Knowledge Retrieval** | I1/I3 constrain exam and item structure; R1 identifies meaningful source units; the original teacher-synthesis observation connects relevant knowledge to the requested scope. Combine those abstractions before writing items. | Exam model, interpreted request, source content and approved application knowledge → an exam plan with applicable constraints and selected supporting material. | A suitable plan and source packet are still not questions or correct solutions. **How do we generate and verify the package?** |
| **4. Generation and Verification Pipeline** | The human problem includes AI errors, and the formal result requires content, keys, explanations, structural compliance and review findings. The committee analogy can later motivate independent responsibilities here. | Plan, constraints and supporting knowledge → draft questions, linked keys/solutions, deterministic and content-review findings, and any addressed revisions. | Even a checked draft is not yet a teacher's completed task. **How can the teacher understand, review, revise, retain and export it?** |
| **5. Product Wrapper: workspace, AI chatbot and supporting teacher workflows** | V1, V2 and W1 connect the package to teacher views, edits and interaction; the original acceptance criteria include usability and teacher approval. Group1 slides 18–21 connect the engine to the teacher's wider workflow. | Teacher intent and task state, draft package and review evidence → guided interaction, organized work, teacher decisions and usable approved outputs/views. | This raises later questions about interaction and reducing teacher effort. It also feeds clearer requests and revision instructions back into the earlier functions. |

The numbered sequence is an explanatory order, not a claim that modeling is redone before every file read or that the wrapper runs only at the end. Modeling defines shared contracts; input processing → planning/retrieval → generation/verification is the main transformation; the wrapper surrounds that flow and returns teacher feedback. Verification findings may return to the relevant earlier function rather than requiring a whole-exam restart.

This grouping preserves the older responsibilities: intake/modeling now separates into 1–2; retrieval remains in 3; generation/verification remains in 4; review/export spans the package checks in 4 and the teacher interaction/rendered delivery in 5; workspace/chat remains in 5. No responsibility should disappear because its heading changed.

The later ideas remain attached to their causes without being developed into new sections here: multi-stage intake belongs under 2; diversity/mutation and LLM-assisted extraction of reusable question transformations connect 3–4; architecture/model/repair comparisons belong under 4; guided chatbot interpretation and existing teacher workflows belong under 5. Their detailed treatment awaits the user's continuation.

## 6. Reconciliation with Group1 and decisions still open

| Group1 material | What must survive | What the required opening still needs |
| --- | --- | --- |
| Slides 1–2: growing problem and formal definition | The usable exam package, teacher/application input distinction, correctness, blueprint compliance and usability. | A friendly problem statement and paired request/receive example before the formal contract; then concrete-to-abstract I/O. Application inputs were present in slide 2 and must remain visible in both views. |
| Slides 3–4: shared structure → configurable blueprint | The distinction between recurring structure and per-exam values; explicit retain/ignore reasoning. | Three related patterns with provenance, followed by a derivation from each pattern, rather than only one structure example and a formula. |
| Slide 5: input/data, generation rules, quality control | The connected responsibilities and feedback from checks. | The current five-way functional grouping, derived from the preceding models rather than asserted as a feature inventory. |
| Slides 6–11 and 13–17: baseline, roles, corpus, quality, diversity and pipeline | The questions and trade-offs that motivate later architecture. | Keep them downstream of the opening; role lists and benchmark tables cannot substitute for the opening reasoning chain. |
| Slides 18–23: teacher workflow, whole problem graph and recurring CT | Teacher effort, guidance, review/reuse and the return to the whole problem. | Connect the wrapper to functional subproblem 5 without adding feature sections during this audit phase. |

Three matters remain explicit for the next reconciliation: **(1)** which original observations the user means by the three global opening patterns, their wording and how the remaining local patterns relate to them; **(2)** the small conceptual-schema gaps identified above; and **(3)** the distinction between the different proposed export lists and verified routes. These do not prevent preserving the required order or the five functional subproblems now.

The governing narrative test is whether each stage answers the previous question and makes the next one necessary: **What does the teacher need? → What is given and required? → How do we represent it? → What repeats? → What can we generalize? → Which functions must solve the resulting task?** That is the user's line of thought to preserve through later revisions.

## 7. Cross-check against audit 03

Audit 03 confirms the five headings and exposes responsibilities that must remain explicit when this audit is used later. **Exam Modeling** must retain question/group/key/visual identity, source/provenance fields and approval state, not only section counts and a blueprint. **Input Processing** must include validation, OCR or parsing boundaries, removal/storage controls where the original input names them, and visible unresolved findings. **Planning and Knowledge Retrieval** must pass source locators and selected evidence or instruction context to the writer; retrieval quality figures are bounded experiments, not proof that every slot is grounded. **Generation and Verification** must retain visual work (Illustrator), code/format checks, blind solving, reviewer attribution, bounded repair and unresolved signals. **Product Wrapper** absorbs the original Review and Export branch but must keep revision history, linked-key invalidation, approval, reuse/comparison, provenance, workspace state and the five distinct chatbot intentions. These are responsibilities, not extra top-level functions.

The five headings are a **functional** decomposition. They must not be narrated as five chronological stages. Drafting → blind solve → compare → targeted repair is a **temporal/algorithmic** view inside Generation and Verification. The wrapper crosses the other functions and can return teacher decisions to the affected function; it is not only a final step. Artifact handoffs explain dependencies, so independence means a testable contract, not zero data sharing.

Evidence must not silently become baseline. The NEW deck images E1–E5 and the synthetic Composer packet described by audit 03 illustrate visible surfaces or a prepared example; they do not prove a live run, complete conversion, independent solving, approval, export, or reliability. The 98.5%/65-of-66 and retrieval figures are bounded, user-supplied historical results with their own denominators and contracts, not broad ASTRA behavior. The concrete request/receive pair in this audit is likewise illustrative. Keep these evidence labels beside any later pattern-to-decision explanation.
