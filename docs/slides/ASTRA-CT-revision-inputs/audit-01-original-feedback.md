# ASTRA — Audit 01: original deck and teacher feedback

December 1, 2026. Bounded source audit for the root consolidator. **READ/AUDIT ONLY:** source PPTX files were not edited and nothing was uploaded. This document maps the original reasoning, feedback and content to preserve; it does not write a new slide narrative. The latest user corrections control the A/B opening. [V9, L1071][V9].

## 1. Sources and limits

| ID | Actual source inspected | Coverage |
|---|---|---|
| G1 | `/Users/huynguyen/Downloads/Group1.pptx` | All 23 slides in presentation order: actual native shape/table text and embedded notes read from the PPTX archive. Original baseline designated by the user. |
| FB1 | `/Users/huynguyen/Downloads/IMG_6D3141A53BB1-3.jpeg` | Actual photograph visually read. Image #1 in the original user message: beginning of feedback. |
| FB2 | `/Users/huynguyen/Downloads/IMG_6D3141A53BB1-2.jpeg` | Actual photograph visually read. Image #2: middle feedback and overlapping continuation. |
| FB3 | `/Users/huynguyen/Downloads/IMG_6D3141A53BB1-1.jpeg` | Actual photograph visually read. Image #3: ending feedback. Roster below the comments excluded. |
| CT | `/Users/huynguyen/Downloads/Slide01-IntroCompThinking.pdf` | All 12 pages' text; page 5 additionally rendered and viewed. |
| BRIEF | `/Users/huynguyen/Downloads/2026_Project_Virtual_Assistant_Academic-03.pdf` | All 9 pages' text; page 7 additionally rendered and viewed. |
| V1 / V9 | `VERBATIM-USER-INPUTS.md` | Entire 1,074-line supplied record read, including the initial written specification and all populated later user messages. Citations identify the original input and line. |
| GR | `/Users/huynguyen/Downloads/Group1-report.docx` | Actual document text read; supporting account of G1, not independent experimental evidence. |
| SYN | `/Users/huynguyen/Downloads/Tong-hop-noi-dung-lam-slide.pdf` | Supplementary older synthesis: opening and relevant CT sections read; pages 6–7 viewed. **Not read in full.** Used only to identify a different historical three-pattern list. |
| NAV | `SOURCE-OF-TRUTH.md` | Read first for navigation; original messages/files remain the substantive sources. |

The numbered duplicate CT and BRIEF PDFs named in User input 1 are byte-identical to the unnumbered copies above (hash-compared). Later generated decks were not used as the narrative baseline.

**Unverified:** rendered layout of G1. A read-only LibreOffice conversion in temporary storage exited 134 without producing a PDF. The slide audit therefore rests on the actual PPTX's native content/notes, not a successful rendered visual review. All three feedback photographs were inspected visually. Source hashes were checked unchanged after the audit.

The course defines the pillars as decomposition into manageable parts, recognition of similarities/repetitions, retention of important information through abstraction, and executable step-by-step algorithmic design. Its design/implementation/analysis loop supports the original iterative close. [CT, pp. 5, 10–12][CT]. The project rubric asks for clear input/output/boundary, explained application of the pillars (35%), and difficult decisions, alternatives, trade-offs and iterative evidence (40%). A pillar label or feature list alone does not supply that reasoning. [BRIEF, p. 7][BRIEF].

## 2. Original slide-by-slide reasoning chain

This is a record of G1, not a proposed reordered deck. Every row cites the exact original slide.

| Slide / original title | Reasoning job → next question | Preservation / smallest issue |
|---|---|---|
| **1 — Map of the Line of Thought** | One exam task grows through L1–L5 into teacher workflow support → what makes an exam package usable? | Preserve the qualitative progression and recurring pillars. The latest A/B opening controls detailed order. [G1, s1 and notes][G1]; [V9][V9]. |
| **2 — Formal Problem Definition** | Teacher request + application knowledge → paper, key/solutions and review flags, constrained by correctness, blueprint and usability → what recurs? | **Application knowledge is already present here.** Preserve both input classes; add the missing friendly statement, paired example and typed I/O view. [G1, s2][G1]; [FB1][FB1]. |
| **3 — Recognizing Patterns in Exam Creation** | Similar exam structure despite different items → reusable blueprint → which rules matter? | Preserve observation → regularity → implication. The papers are illustrative, not measured evidence. Counts/coverage vary by request. [G1, s3 and notes][G1]. |
| **4 — From Patterns to Abstraction** | `E = Φ(T, K; θ)` retains structure/constraints and ignores incidental past details → how to split the mapping? | Preserve defined symbols and keep/ignore comparison. This model abstraction does not replace concrete input/output type abstraction. [G1, s4][G1]. |
| **5 — Decomposing the Exam Generation Problem** | Input/Data → Generation Rules → Quality Control; findings guide revision → test a simple drafting baseline. | Preserve all responsibilities and feedback. Latest five functions refine this grouping rather than deleting it. [G1, s5][G1]; [V9][V9]. |
| **6 — Naive LLM Loop: The Baseline** | Draft/self-check/regenerate risks drift, dependent checking and poor traceability → how do people separate exam work? | Preserve the alternative and motivation. Notes call these risks unmeasured here. [G1, s6 and notes][G1]. |
| **7 — The exam committee becomes an agent system** | Committee responsibilities map to system roles → give each separated role a job. | Preserve the analogy. Explain why separation helps; do not present the analogy as a measured study. [G1, s7][G1]; [FB1][FB1]. |
| **8 — Agent responsibilities and the stopping rule** | One clear/testable job per role → how do roles communicate? | Preserve blind solving and the stopping rationale. Explain the derivation from s7; Educator's separate status is open. [G1, s8][G1]; [FB1][FB1]. |
| **9 — One contract for every agent** | Goal/Input/Output/Tools/Gate/Review flag → how does a vague request become a definite blueprint? | Preserve the shared-interface idea; it is not itself the routing algorithm. [G1, s9][G1]. |
| **10 — Teacher intent becomes a fixed blueprint** | Request → curriculum mapping → clarify gaps → fix blueprint → what knowledge supports it? | Preserve clarification/conflicts. Pattern Recognition labels a procedure without clearly stating its motivating regularity; rounds/acceptance are open. [G1, s10][G1]. |
| **11 — Focus on Composer and Retriever: the corpus** | Teacher knowledge/profiles → approved corpus → selective context → how to evaluate retrieval? | Preserve the knowledge-synthesis idea. Give a concrete request/slot → retrieved material → Composer-input example. [G1, s11][G1]; [FB2][FB2]. |
| **12 — Metrics for retrieval and coverage** | Relevance/ranking/coverage/gaps/provenance → judge the whole output. | Preserve dimensions later. Numerical values are targets, not established achievements. [G1, s12][G1]; [GR, §6.1][GR]. |
| **13 — The output problem: format, quality, cost, diversity** | Containers differ from quality; checks and trade-offs reveal diversity as another problem → compare approaches. | Preserve that distinction. Agreement is a signal; cost/time/quality targets are not measured results here. [G1, s13][G1]. |
| **14 — Diversity subproblem: two approaches** | Large example context versus preassigned templates/parameters → proposed hybrid. | Preserve alternatives/trade-offs. Unsupported absolutes and the user's later semantic-mutation account need reconciliation, not automatic reuse. [G1, s14][G1]; [V1, L855–884][V1]. |
| **15 — The composing pipeline** | Plan → Compose → Check → Confirm, with bounded repair → specify control rules. | Preserve stages/teacher review and the explicit distinction between proposed repair and no-repair benchmark runs. [G1, s15][G1]. |
| **16 — Rules and Orchestrator states** | What must hold versus what happens next → compare configurations. | Preserve declarative/imperative separation. Original Gemini settings must not be assigned to later Haiku results. [G1, s16][G1]; [V1, benchmark material][V1]. |
| **17 — Benchmark results and tuning parameters** | A/B/C time/cost/success → identify parameters, then zoom out. | Preserve comparison questions. Results are source claims; `[TEAM TO SET]` values remain open. [G1, s17][G1]. |
| **18 — Transfer: exam writing becomes one part of a virtual assistant** | Engine + interface + assistant + environment → each wrapper branch needs its own reasoning. | Preserve the reason for zooming out. Detailed later sections await user guidance. [G1, s18][G1]; [V9][V9]. |
| **19 — UI/UX for teachers: user patterns drive a low-friction interface** | User assumptions → task names/progress/readability rules → need assistant guidance. | Preserve usability/visible uncertainty. Need ASTRA examples; distinguish persona assumptions from observations. Current heading is Pattern → Abstraction, despite photographed Decomposition criticism. [G1, s19][G1]; [FB2][FB2]. |
| **20 — The assistant guides vague requests along predefined flows** | Vague request → ExamRequest → pipeline/progress → post-generation work. | Preserve reduced teacher effort; explain the link. Current notes say Pattern → Algorithm; later user decisions add semantic interpretation and finite supported instructions. [G1, s20][G1]; [FB2][FB2]; [FB3][FB3]; [V1][V1]. |
| **21 — Extra features: teachers refer back to past exams and revise them** | Reuse/edit → versions/comparison/safe operations → redraw the whole problem. | Preserve review/edit/reuse. Keep proposed operations/extensions distinct from verified behavior. [G1, s21][G1]. |
| **22 — Graph of the whole problem: one function grows into five layers** | Summarizes dependencies and open/proposed choices → close the argument. | Preserve the tree. Reconcile latest five functions; s14 proposes a hybrid while this slide leaves diversity alternatives open. [G1, s22][G1]; [V9][V9]. |
| **23 — Wrap-up: reasoning across all four pillars, and the continuous loop** | Reasoning/pillar matrix + design → do → test → analyze → refine. | Preserve iteration. Pattern cells often name rules/questions rather than regularities; algorithm cells need understandable examples. Inherited template notes are not ASTRA evidence. [G1, s23][G1]; [FB3][FB3]. |

## 3. Exact teacher-feedback map

Quotes are visible excerpts, preserving the teacher's wording. FB2/FB3 overlap; the continuation is counted once. No current slide change is claimed.

| Item / exact feedback excerpt | Photo citation | Original slide and minimal response |
|---|---|---|
| **F01:** “Need a human-language description (3-4 lines)” including user input, the problem and system output/result in human language. | [FB1, first main bullet][FB1]. | **s2/opening:** supply A.I before the formal view; explain what ASTRA does for a general audience. [G1, s2][G1]. |
| **F02:** “Need sample input and corresponding sample output”. | [FB1, second main bullet][FB1]. | **s2–3/opening:** show one paired request/result. Illustrative paper structures on s3 are not that pair. [G1, s2–3][G1]. |
| **F03:** “name of input/output, the corresponding data type of the input/output”; requested title: “Abstraction of Problem Definition into Formal Specification”. | [FB1, third main bullet][FB1]. | **s2 and s4:** names/symbols are present; concrete carriers/data types are missing. Latest user separates A.II and A.II.2 while retaining this substance. [G1, s2, s4][G1]; [V9][V9]. |
| **F04:** “need to explain how the pattern is used or applied”; “slide 7 and 8 need more explanation (in human language) why they are related”. | [FB1, pattern-application bullet and first sub-bullet][FB1]. | **s7→8**, and criterion for every pattern: observation → retained principle → design consequence. Explain why the committee analogy leads to the selected task split. [G1, s7–8][G1]. |
| **F05:** “if the Pattern resulted in Decomposition, you should point out clearly”; merely putting “decomposition” in a corner “will NOT receive any score.” | [FB1, second sub-bullet under pattern application][FB1]. | **s7→8:** make the causal link explicit. In B.III, explain functional boundaries before expanding roles. [G1, s7–8][G1]; [V9][V9]. |
| **F06:** “Algorithmic design are unclear on how it is related to the pattern.” | [FB1, bottom][FB1]; [FB2, top][FB2]. | General criticism, followed by **s11 and s19** examples. Explain why the observation leads to this method. [G1, s11, s19][G1]. |
| **F07:** “Slide 11: what do you mean by ‘Composer receives focus context’?”; asks for an application example/screenshot if needed. | [FB2, first example][FB2]. | **s11:** show a particular slot/request, selected knowledge/profile and resulting Composer input. No screenshot or trace has been invented here. [G1, s11][G1]. |
| **F08:** “Slide 19: need example/screenshot to prove you use the pattern”. | [FB2, second example][FB2]. | **s19:** pair the user difficulty with an actual ASTRA interaction/screen. [G1, s19][G1]. |
| **F09:** “Name the pillar correctly or show the relationship with the pillar more clearly”; asks how “Animation & live progress updates” / “Steady visual feedback at every pipeline stage” / “(‘dopamine’ pacing)” relates to Decomposition. | [FB2, second main bullet][FB2]; continuation [FB3, top][FB3]. | **s19:** explain waiting/uncertainty → UI rule. The quoted progress wording matches, but current G1's main derivation says **Abstraction**, not Decomposition. Record the version uncertainty. [G1, s19][G1]. |
| **F10:** “Slide 20: I don't see why Decomposition has anything related to the pattern on slide 20.” | [FB2, lower text][FB2]; repeated [FB3, upper text][FB3]. | **s20:** explain why vague/incomplete requests motivate the chosen responsibilities/steps. Current slide/notes label Pattern → Algorithm; do not claim this audit removed a Decomposition label. [G1, s20 and notes][G1]. |
| **F11:** “Pattern column doesn't look like Pattern.” “Need example/screenshot for last column (Algorithmic Des) to prove your point. I don't understand the content in that column”. | [FB3, bullets under “Slide 23:”][FB3]. | **s23:** replace labels/questions with actual regularities where justified; connect algorithm cells to a concrete earlier sequence/example. Do not fill cells merely for symmetry. [G1, s23][G1]. |

## 4. Preservation map for the user's A/B opening

The following maps existing substance to the latest required opening. It does not supply new slide copy or a new architecture.

| Required section | Preserve from the supplied sources | Minimal correction / boundary |
|---|---|---|
| **A.I Human Language Problem Statement** | Accurate, correctly structured exams at suitable difficulty; manual writing/checking takes time; AI can give wrong questions/answers. Requirements/materials → exam, answers/explanations, checks → teacher approval. [V1, L547–551][V1]; [G1, s2][G1]. | Add 3–4 friendly lines and paired example. The organic-chemistry request in V1 has a blank output; an actual matching ASTRA result has not been selected. Generation is separate from teacher approval. [V1, L552–556][V1]; [FB1][FB1]. |
| **A.II Formal Specification** | Given/Find structure, both user and application inputs, package outputs and correctness/blueprint/usability constraints. [G1, s2][G1]; [V9][V9]. | Input left / output right; explicitly define needed objects. User requirements/files differ from approved corpus/preprocessed application resources. This input separation is itself decomposition, as the user says. |
| **A.II.2 Abstraction of Input/Output** | Original file lists and question/key data specification. [V1, L473–532, L560–619][V1]. | Concrete formats/content → computational objects. Preserve matrix addresses/structure, question groups, source meaning and needed visuals. The user's natural-language example does not establish a universal plain-string representation for tables/images. |
| **B.I Pattern Recognition** | The recoverable direct-user trio below and the user's bridge: authoring synthesizes knowledge within relatively stable templates. [V1, L654–662][V1]; [V9][V9]. | Explain their relationship. Keep the opening trio's final identity/placement marked uncertain; do not invent three new patterns. G1 s3 allows counts/coverage to vary within reusable structure. [G1, s3][G1]. |
| **B.II From Pattern to Abstraction** | G1 s4's retained rules versus incidental details; V1's common matrix/question model. [G1, s4][G1]; [V1, L663–675][V1]. | For each accepted pattern, state retained fields/rules, ignored detail and why. Ignoring file containers after faithful extraction does not authorize losing structure/content. A uniform schema retains subject/scope and group dependencies. |
| **B.III Decomposition** | Latest five functions: **Exam Modeling; Input Processing; Exam Planning and Knowledge Retrieval; Generation and Verification Pipeline; Product Wrapper (workspace, AI chatbot, supporting teacher workflows).** [V9][V9]. | Derive each function from the task/representations, not merely roles. Preserve old intake, retrieval, generation, verification, review/export and workspace responsibilities inside the new grouping. [G1, s5, s10–11, s15, s18–21][G1]; [V1, L632–645][V1]. |

### Recoverable pattern wording — preserve verbatim, do not silently adopt as final

The user's intake/modeling table explicitly supplies:

1. “Teachers reuse standard structures, matrices, or prompts; layouts, question counts, and duration repeat for THPT/V-ACT exams.” [V1, L654][V1].
2. “Reference materials and matrices are uploaded in diverse file formats (PDF, DOCX, CSV, TXT, images) and edited frequently.” [V1, L657][V1].
3. “Questions use standard formats (MCQ, T/F, short-answer) and multi-question groupings (cloze, passage-based).” [V1, L660][V1].

These are the user's sentences, not audit-generated replacements. The latest message requests three related opening patterns without listing them again. SYN §5.2 has a different historical trio: standardized structure, distractor/misconception regularities and teacher command syntax. Do not choose a trio merely because a source lists three items. Pattern wording normally follows subject + frequency + verb + object; no frequency percentage or independent study should be invented. [V1, L544][V1]; [V9][V9]; [SYN, pp. 6–7][SYN].

### Details that must remain available

- **Input/data detail:** teacher prompt string; optional matrix/reference PDF/DOCX/MD/TXT/CSV/JSON, with images also mentioned elsewhere; approved application knowledge/preprocessed inputs. Preserve optionality and the user/application distinction. [V1, original tables, L657–667][V1]; [V9][V9].
- **Question/key model:** format enum; grouped questions; ID/Section/Topic; difficulty/scoring; optional TikZ/asset/caption visual; MCQ/T-F options versus short answer; format-dependent answers, explanation, Solver-agreement signal, source excerpts and teacher approval. Do not replace the typed content with a generic “AI text” box. [V1, L508–532, L595–619][V1].
- **Output distinction:** the broader proposed PDF/DOCX/LaTeX/Markdown/JSON list differs from student PDF/DOCX/TEX/MD and key JSON in the typed table; later prose adds TXT/CSV. Preserve the canonical-data/rendered-view question; tested routes are unverified here. [V1, tables and review/export section][V1].
- **Project scope:** chosen THPT Math, Physics, Chemistry, Biology, History, Geography and English; V-ACT 120-question scope across the stated domains. Subject exclusions are the team's scope rationale, not universal facts. [V1, L534–543, L621–630][V1].
- **Later decisions:** multi-step input processing, correlated-dimension mutation, LLM augmentation, architecture/model/effort/repair choices, and chatbot semantic intent/finite supported actions/scenario-based development. Keep alternatives and failures for the user's later guidance. Contextual implementation history is not automatically ASTRA evidence. [V1, L544, L855–1039][V1]; [V9][V9].
- **Evaluation:** retain ranked criteria and original conditions/denominators. Targets on G1 s12–14 and the old s16–17 configuration must not be merged with later results as one controlled experiment. Do not let the benchmark replace the A/B reasoning chain. [G1, s12–17][G1]; [V1, benchmark material][V1].

## 5. Unresolved / unread / uncertain

| Item | Exact status |
|---|---|
| Opening trio | Three direct-user sentences are recovered; their exact placement as the global B.I trio is not explicitly reconfirmed in the latest message. No replacement trio is invented. [V1, L654–662][V1]; [V9][V9]. |
| Feedback versus stored labels | Photos criticize Decomposition on s19–20; stored G1 instead labels the main derivations Abstraction/Algorithm. Exact binary shown to the teacher is unknown. Preserve the conceptual feedback and original slide references. [G1, s19–20][G1]; [FB2][FB2]; [FB3][FB3]. |
| Example and exports | Corresponding Chemistry output is blank in V1. No matching app capture or export-route replay was selected/performed here. [V1, L552–556 and export sections][V1]. |
| Data boundaries | Exact ID/address uniqueness, group/shared-stimulus dependencies, statement-level key addressing, approval-version binding and image/structured-content representation are not fully settled by the opening tables. [V1, typed specification, L660–675][V1]. |
| Later decisions/evidence | Diversity status conflicts between G1 s14 and s22; user later describes semantic mutation. Benchmarks, implementation claims and actual application behavior were not independently replayed. Await the user's later section guidance. [G1, s14, s22][G1]; [V1][V1]. |
| Visual coverage | G1 native content/notes audited, rendered layout unverified because conversion failed. Photos fully visually read. CT/BRIEF fully text-read; selected pages visually checked. SYN only partly read. No claim of a complete visual inspection of every PDF page. |

## 6. Source identity and audit verification

All six primary source hashes below were rechecked unchanged after the audit. The verbatim record read has SHA-256 `b7b5bcfb505696fd571a8e461e4c29d71fb8090b61249fcc0e250a7c320dec17`. Only this Markdown report is the deliverable; extraction/rendering scratch files stayed in temporary storage.

| Source | SHA-256 |
|---|---|
| G1 | `8414b2eaf503336360ee8ceafccb1df1aa8cae42bea75dbd2e03df8de31deee6` |
| FB1 (`…-3.jpeg`) | `de8e57ae5ee890d5dda7090e01769d3ea3e80199a4818e615754b43c851447b1` |
| FB2 (`…-2.jpeg`) | `ed8a9294bfd07887a0c06d5cd77e1700acb890cda1c1fcbfbff47c3d92536e71` |
| FB3 (`…-1.jpeg`) | `befd1ff7223d05910b608b52c6e7d36b5522044b3165c27114abc6820884647b` |
| CT | `fc2907390fd07f78daf7a231ea241aee478315d9cf8064beb7de5ef7e4da7b6d` |
| BRIEF | `5c391e62f19f156aa1c44102092ec610a130eefc80c41bec824c4258691ba6aa` |

[G1]: /Users/huynguyen/Downloads/Group1.pptx
[FB1]: /Users/huynguyen/Downloads/IMG_6D3141A53BB1-3.jpeg
[FB2]: /Users/huynguyen/Downloads/IMG_6D3141A53BB1-2.jpeg
[FB3]: /Users/huynguyen/Downloads/IMG_6D3141A53BB1-1.jpeg
[CT]: /Users/huynguyen/Downloads/Slide01-IntroCompThinking.pdf
[BRIEF]: /Users/huynguyen/Downloads/2026_Project_Virtual_Assistant_Academic-03.pdf
[GR]: /Users/huynguyen/Downloads/Group1-report.docx
[SYN]: /Users/huynguyen/Downloads/Tong-hop-noi-dung-lam-slide.pdf
[V1]: VERBATIM-USER-INPUTS.md#user-input-1
[V9]: VERBATIM-USER-INPUTS.md#user-input-9

## 7. Bounded cross-check of audit 02

Read [audit 02, §§1–7](audit-02-user-intent-ct.md) against the original/feedback map above. No required A/B section or one of the five user functions is lost. It preserves application inputs, typed/grouped content, separate teacher approval, review/export responsibilities and the functional—not strictly chronological—nature of the decomposition.

- **Pattern-selection risk:** audit 02 correctly leaves the global trio unresolved. Its C-A/C-B/C-C groupings are newly authored, explicitly unapproved mappings, not three patterns supplied by the user. The description of C-A as the “cleanest” chain is an editorial preference, not source evidence. Root should not promote those candidates into an approved opening or substitute them for the exact I1–I3 source sentences. [Audit 02, §3](audit-02-user-intent-ct.md); [V1, L654–662][V1]; [V9][V9].
- **Teacher requirements still needed beside that intent map:** explicitly explain s7→8's pattern-to-task split; demonstrate s11's focused context and s19's UI response; explain s20's connection; repair s23's pattern/algorithm cells with understandable examples. Audit 02 did not independently read the photos and cannot replace these exact requirements. Preserve the stored-label/photo mismatch on s19–20. [G1, s7–8, s11, s19–20, s23][G1]; [FB1][FB1]; [FB2][FB2]; [FB3][FB3].
- **No false application result found:** audit 02 labels its Chemistry receive-side example conceptual, not observed. Keep that qualifier wherever reused; it does not complete the missing captured request/result evidence. Its warning that a common schema does not prove grouped questions independent also matches the original-source issue. [Audit 02, A.I and A.II.2](audit-02-user-intent-ct.md).
- **Coverage clarification:** the final, non-newline-terminated User input 10 has now also been read. The earlier 1,074 count was newline delimiters; the record has 1,075 logical lines. Input 10 explicitly confirms Group1 is the old/original deck and the newly supplied deck is evidence. This supports audit 02's authority statement. [User input 10](VERBATIM-USER-INPUTS.md#user-input-10).
