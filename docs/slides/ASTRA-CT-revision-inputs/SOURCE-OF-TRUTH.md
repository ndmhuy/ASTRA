# Source hierarchy and current phase

## User correction — authoritative

1. `/Users/huynguyen/Downloads/Group1.pptx` is the ORIGINAL proposal deck. Revise this deck according to the teacher feedback photographs. Preserve the user's reasoning and original substance.
2. `/Users/huynguyen/Downloads/ASTRA_Final_Classroom_EN.pptx` is the NEW deck supplied as evidence/assets only. It is NOT the baseline deck to replace or reorganize Group1.
3. Previous generated decks under `ASTRA-CT-final` are superseded as a narrative baseline. Do not use them to overwrite the user's intended flow.
4. Course PDFs define the CT terms. The photographs are the teacher's direct feedback.
5. All slide text and presentation notes must be English. The presentation and delivered supporting documents must concern ASTRA only; another project's history/implementation is context, never ASTRA evidence.
6. CURRENT PHASE: reread and reconcile all initial inputs, divided among workers. Do not modify PPTX files or upload anything. The user is still explaining later sections. Produce bounded source audits first; do not add new feature sections or redesign the story.

## User's required opening sequence — preserve

A. Problem Definition
I. Human Language Problem Statement — 3–4 friendly lines saying what the app does, the problem, inputs and outputs; a paired example Request: "Create an exam ..." -> Receive: ...
II. Formal Specification of the Problem — Given ..., find/produce ..., subject to ...; a diagram with INPUT on the left and OUTPUT on the right. Separate teacher/user inputs from application inputs (approved corpus and preprocessed data). This separation is also decomposition of the problem. Define other necessary objects explicitly.
II.2. Abstraction of the Input/Output — first show concrete file/content formats, then generalize into a computational representation. Do not reduce everything to natural language if structured matrices/images require a different representation; explain the boundary without changing the user's intent.

B. Computational Thinking — How we solve the problem
I. Pattern Recognition — three patterns and their relationship. Central idea: exam authoring synthesizes knowledge within relatively stable templates. Preserve the user's patterns; inspect Group1 and initial written material before choosing their exact wording. Patterns are complete ordinary sentences, normally S + frequency + V + O.
II. From Pattern to Abstraction — explicitly derive retained fields/rules from each pattern, say what is ignored for this purpose, and why.
III. Decomposition — derive functional subproblems from the preceding patterns/abstraction:
1. Exam Modeling
2. Input Processing
3. Exam Planning and Knowledge Retrieval
4. Generation and Verification Pipeline
5. Product Wrapper: workspace, AI chatbot and supporting teacher workflows.

Keep all of the user's ideas available. Do not replace the reasoning chain with feature lists, role lists, benchmark tables or defensive disclaimers. Tables and diagrams are encouraged when the relationships are explained. Every slide needs an accurate purpose/title, a conclusion, and a connection to the next question. A CT label alone proves nothing.

## Initial written problem content to retain

Teachers need accurate, correctly structured exams at appropriate difficulty; writing/checking manually takes time; AI can produce wrong questions/answers. Given teacher requirements and approved reference materials, generate an exam package with answers/explanations, check it, and present it for teacher approval.

USER INPUTS: teacher prompts (topic, curriculum scope, general difficulty, custom rules); optional exam matrix (count, duration, sections, scoring, topic/difficulty per question); optional reference materials (curated/uploaded curricula, sample papers, supplemental files).
APPLICATION INPUTS: approved curriculum/exam corpus, preprocessed passages and question/topic profiles, format templates/blueprints, curriculum metadata, supported validation rules; verify exact implementation separately. Application inputs were missing in earlier tables and must be visible in both informal and formal views.
OUTPUTS: student paper (stem, visuals, response space), teacher answer-key (every question, visuals, answers and step-by-step explanation), review signals and teacher approval. Keep generation separate from final teacher approval. Intended export formats include PDF, DOCX, LaTeX, Markdown and JSON; distinguish proposal from verified routes.

User's original data specification:
- Teacher prompt: string. Matrix and references: pdf/docx/md/txt/csv/json (initial narrative also mentions images/OCR).
- Questions: format/group enum; group pair<enum,array<question>>; ID int, Section int, Topic string; Difficulty enum; Scoring float; visual object<TikZ:string,asset:string,caption:string>|null; MCQ/TF options map<enum(a,b,c,d),string>; short answer null.
- Keys: same Question ID; MCQ enum(a,b,c,d); TF map<enum(a,b,c,d),boolean>; short answer float|integer|string; explanation string; Blind Solver agreement boolean; source excerpts array<string>; teacher approval boolean.
- Initial table listed student files pdf/docx/tex/md and key json. Do not silently erase the discrepancy with the broader proposed export list: distinguish canonical data from renderable views rather than inventing tested support.

SCOPE: THPT Math, Physics, Chemistry, Biology, History, Geography, English; V-ACT 120 questions across Vietnamese, English, Math, logic, data analysis and scientific reasoning. Rationale: standardized, demanded exam formats. Literature is outside the chosen multiple-choice focus; Informatics, Technology and Economics/Law were excluded because of limited reference/sample material. Treat this as project scope reasoning, not universal facts about those subjects.

## Preserve for later, do not add in this phase

1. Multi-step input processing: heterogeneous teacher files, faithful extraction, matrix conflict handling, normalized scope and structured exam plan. Explain alternatives tried and why the chosen stages are needed.
2. Diversity/mutation: overloading Composer with templates/instructions can reduce variety. Alternative of dumping 30 examples to make 10 questions costs context and still repeats. Decompose a question into correlated dimensions (topic, real-world context, reasoning operation); preassign compatible instruction packets rather than letting Composer choose all dimensions. Example: laboratory + connect multiple facts + geometry. Distinguish semantic mutation from shuffling questions/options.
3. LLM augmentation: limited source examples make manual feature extraction expensive. Derive forward/inverse questions, changed viewpoint/representation and other common transformations from existing examples; keep conceptual constraints. User explicitly wants question examples and app output illustrations. No measured diversity benefit may be invented.
4. Multi-agent architecture, model/effort and repair: explain the decisions and comparisons, not only final roles. One-shot -> sequential separated drafting/blind solve -> parallel sections -> old loop failure -> targeted loop. Preserve the evidence boundaries.
5. Chatbot/product wrapper: reduce teacher effort and provide guidance. Original approach treated chatbot as a user operating the app; observed difficulty led to finite Instruction Library/existing handlers; semantic intent before instruction; scenario-dataset-informed interpretation instead of patching isolated phrases. Dataset is not LLM training. Distinguish view/check/help/edit/do-not-edit for the same answer.

Initial functional decomposition was intake/modeling, retrieval, generation/verification, review/export, workspace/chat. Latest five-way outline above supersedes grouping but NOT the substance of those responsibilities.

## Initial evaluation material — preserve as evidence, not the opening story

The user supplied a ranked evaluation: Tier0 format/PDF hard gate; Tier1 accuracy target95% and zero regression; Tier2 detect wrong answers and minimize false alarms; Tier3 latency/reliability and tokens/cost.
Historical Haiku5.5 one-shot50/66; seqL0 58/66; parL0 54/66; oldloop seq58->52 FP9->19, par54->46 FP5->18. v2 seq55->65/66 FP2; par63->65/66 FP0; seq223.8s vspar186.2s (-16.8%); both final configs retain one unflagged error. Different historical contracts/prompts mean not a matched causal study. Correctness rubric/labeler not fully specified in cited report. Three22-question calculus runs per configuration, not all subjects.
Retrieval/topic-only31-query comparison is user-supplied; do not claim independently replayed. Structured-retrieval and liveRAG experiments have separate denominators and completion limits. New attached deck includes additional chat and solver pilots: audit their source status before reuse; it is not automatically a primary experimental record.

The user's latest priority is preserving the line of thought and breaking the problem down. Do not let a benchmark audit replace that story. Later analyses remain under the user's guidance.
