# ASTRA — Input-processing reasoning and workflow bridge

## Authority

Read LATEST-USER-GUIDANCE.md verbatim first. Earlier context and all original user messages are in ../ASTRA-CT-revision-inputs/VERBATIM-USER-INPUTS.md; source roles and required structure are in ../ASTRA-CT-revision-inputs/RECONCILED-READING.md. Group1.pptx is the ORIGINAL deck. New classroom deck is evidence only. English slide text and notes, ASTRA-specific. No full-deck redesign. The user now explicitly requests early incremental Drive updates. Publish checked sections into a Group1-based working deck while preserving collaborators’ changes; do not wait for final completion. Preserve the user's ideas and title/description requirements.

## New required reasoning

Every slide needs a specific title (what is decomposed, from what to what), a short explicit description explaining its relationship to preceding reasoning, and a conclusion/next question. Use a locator diagram when zooming into a branch of the growing problem.

Target users are teachers; name that explicitly in the friendly problem statement.

After the preceding pattern-to-abstraction argument, show a coarse algorithm:
Teacher input -> Input processing -> Create exam -> Return the exam package.
Then decompose THAT workflow, visibly. Teacher interaction maps to workspace/chat; Create exam expands into planning/knowledge retrieval and question generation/verification; return includes teacher review/revision/approval/export. Preserve all five functional cores: (1) Exam Modeling, (2) Input Processing, (3) Exam Planning and Knowledge Retrieval, (4) Generation and Verification Pipeline, (5) Product Wrapper. Exam Modeling is a shared representation; Wrapper supports interaction throughout. Do not pretend the five functions are five sequential stages. Explain why the workflow requires each distinct responsibility.

## Input Processing: the user's line of thought

1. Restate the subproblem in ordinary language.
2. The obvious alternative is to give the entire prompt and all raw files to one LLM. Explain problems with examples: large files, irrelevant/incorrect material, cost, lost structure, and confusion between documents with different jobs. Distinguish matrix constraints, sample-paper examples and knowledge references. Say explicitly that this was not selected as the final input strategy; do not invent a live ASTRA experiment if it was only considered.
3. Observed pattern: inputs can be classified by CONTENT/ROLE and PROCESSING COMPLEXITY. Spell both out. A matrix, sample paper and reference can all be PDFs; a text PDF and scanned PDF can need different readers. Images usually require more interpretation than directly extractable text. File extension alone is not sufficient. Preserve the user's observation; avoid turning a routing rule into the pattern itself.
4. Derive a routed algorithm: keep simple recoverable structure with deterministic readers; use OCR/vision or bounded LLM interpretation only where needed; preserve source/role/coverage; reconcile constraints and return structured requirements plus source content and unresolved findings. Research must refine this from actual historical evidence.
5. Give a worked example from mixed input files to the expected structured result, including one ambiguity or partial-read condition. Mark conceptual output versus observed app output.
6. Include an evaluation plan and any genuinely supported ASTRA evidence, without inventing measurements or importing another product's benchmark.

## Evidence and history boundary

The user explicitly asks an agent to trace their earlier struggle and changes across commits. LATEST USER CLARIFICATION: Input Processing and Exam Planning were copied in full into ASTRA as a black box. The development history of this exact shared subsystem IS relevant module-design history and may be recovered across the original repository commits. Do not demand an ASTRA-only development timeline that cannot exist. Continue to distinguish module design/offline tests from an ASTRA integration/live run; preserve module-version or source binding where available. The presentation still remains ASTRA-specific; use subsystem names rather than another product’s name. The internal history researcher must separate source origins and label factual scope. Deck-ready material remains ASTRA-only and may use qualitative alternatives/design rationale; current ASTRA claims require ASTRA evidence.

Read-only history research only. No application edits, Git writes, fetch/deploy/build/install, provider calls or private uploaded teacher-file contents. Keep originals untouched; do not read credentials/account_session.json. Use committed code/docs and public/synthetic fixtures.

## Output ownership

- History researcher: history-evidence.md (internal provenance audit) and deck-safe-history-summary.md (ASTRA-only statements/proposals, with uncertainty).
- Workflow writer: workflow-decomposition-en.md (2–3 bounded slides; specific titles/descriptions; editable Mermaid source or a precise diagram brief).
- Input writer: input-processing-en.md (a coherent 5–7-slide section; no feature inventory).

Coordinate through files and cross-check after first drafts. Do not edit others' files. No new choice of the three global opening patterns. No unrelated feature expansion.

## Live collaboration instruction

The user requests updates to the Drive slides as soon as each bounded section is reviewable, not only at the end. A separate Group1-based working deck will be published immediately. Root alone writes the working PPTX; content workers keep their own source files. Do not overwrite Drive files or rebuild the whole deck independently.
