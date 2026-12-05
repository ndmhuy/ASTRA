# Slide 1

ASTRA

CS252 Computational Thinking

Group 1 · Trial and Success

# Slide 2

Human Language Problem Definition

PROBLEM DEFINITION

ASTRA  |  CT proposal

2

L1

Our system helps high-school teachers and tutors create and check exams. Using a request, approved study materials, and an exam matrix or reference files (when needed), it drafts an exam paper with answers and explanations. 
The system checks that the exam matches the requested topic, difficulty, and format, and that the answers are correct. Detected issues are marked, so the teacher can review the results and approve the final exam. 

INPUT - REQUEST

“Create a 22-question THPT Mathematics exam: 90 minutes, medium difficulty.”

OUTPUT

A student paper
A teacher key with worked solutions
Review findings for the teacher

Next: define what ASTRA is given, what it produces, and what the result must satisfy.

# Slide 3

Given a user request, produce a reviewable exam package

Formal problem definition • user and application inputs stay distinct

L1

3

ASTRA transforms two input origins into one linked, reviewable package.

Next: specify the concrete files, content types and relationships that this contract must preserve.

Given T, K and the resolved constraints θ, produce E subject to scope, structure, scoring, provenance and review requirements.

USER / EXAM AUTHOR INPUTS

T = prompt
optional exam matrix
optional reference materials
optional custom rules

May be explicit, incomplete or conflicting.

APPLICATION INPUTS

K = approved corpus
preprocessed passages and question/topic profiles
curriculum metadata
templates / blueprints / validation rules

ASTRA TRANSFORMATION

Resolve θ for this request
map scope to constrained slots
compose, check and retain findings

E = Φ(T, K; θ)

PRODUCE E

Student paper
linked AnswerKey + explanations
source excerpts and review findings

The user/reviewer decides approval after checking.

Acceptance conditions: requested scope and blueprint are preserved; question/key identities link; structural and scoring checks run; sources and unresolved findings remain visible; generation, export and approval remain separate.

# Slide 4

Concrete files become linked exam objects

Formal I/O begins with actual containers, then preserves their semantic structure

L1

4

Formats may change; addresses, groups, visuals, sources and review state cannot disappear.

Next: make the question and answer-key types explicit.

Boundary | Concrete forms supplied | Preserve in the logical object
User input | Prompt: string
Matrix?: PDF, DOCX, MD, TXT, CSV, JSON
References?: curated/uploaded curriculum, sample exams, supplements; images/OCR also mentioned | Original request; addresses; counts, duration, scoring, topic, difficulty; source identity/locators; extracted text, figures and unread or ambiguous portions
Application input | Approved curriculum/exam corpus
Preprocessed passages and question/topic profiles
Curriculum metadata; templates/blueprints; validation rules | Approved status, source identity, curriculum scope, reusable item attributes and applicable constraints; origin stays distinct from uploaded files
Output views | Student: PDF, DOCX, TEX/LaTeX, MD
Key: JSON in the typed table
Broader proposed views: PDF, DOCX, LaTeX, MD, TXT, CSV, JSON | Canonical exam/key objects plus renderable views; differing proposed lists remain open and are not claimed as verified support

A file extension describes a container. A matrix cell, question group or visual relationship is content, not formatting noise.

# Slide 5

Question and answer-key records keep the links intact

One question identity connects the student view, teacher key, evidence and review state

L1

5

The I/O contract is an object graph, not a loose collection of text strings.

Next: hide file mechanics while keeping the structure needed for generation and checking.

QUESTION RECORD

format/group: enum
group: pair<enum, array<Question>>
id: int; section: int; topic: string
difficulty: enum; scoring: float
visual: {TikZ: string, asset: string, caption: string} | null
options: map<enum(a,b,c,d), string> | null

MCQ/T/F use the supplied option labels; short-answer options are null.

ANSWER-KEY RECORD

question_id: int
correct: enum(a,b,c,d) | map<enum(a,b,c,d), boolean> | float | integer | string
explanation: string
blind_solver_agreement: boolean
source_excerpts: array<string>
teacher_approval: boolean

A question edit requires reconsidering its linked AnswerKey and review state.

same identity

# Slide 6

Abstraction keeps structure while hiding file mechanics

Concrete input/output becomes a reusable logical model without flattening meaning

L2

6

Good abstraction hides storage details while keeping every relationship needed to create, verify and approve.

Now ask what recurs across exam authorship and which rules can be reused.

E = Φ(T, K; θ)  •  Φ combines user intent/material T, application knowledge K and this request's rules θ into package E.

CONCRETE

prompt / PDF / DOCX / image
matrix cells and groups
figures / captions / sources

LOGICAL

Request + SourceContent + Blueprint
addressed slots + Question records
Visual + Evidence + ReviewState

PACKAGE

StudentPaper
TeacherKey
Findings + approval decision

KEEP IN THE ABSTRACTION

User intent and explicit values; matrix addresses/groups; question format, topic, difficulty and score; visual identity; source locators; question–key identity; review findings, version relationship and approval state.

SET ASIDE FOR THIS PURPOSE

File extension, page layout, school/year cosmetics and transport details when comparing the logical model. Keep them available for rendering, provenance and other checks; set aside does not mean delete.

I/O boundaries: intake → structured content; planning/retrieval → constrained slots; generation/checking → linked questions, keys and findings. The wrapper carries review/edit/approval decisions across them.

# Slide 7

Recognizing Patterns in Exam Creation

02   PATTERN RECOGNITION

Comparable exams can share a structure even when their questions change.

ASTRA  |  CT proposal

7

L2

OBSERVATION

IDENTIFIABLE REGULARITY

DESIGN IMPLICATION

Illustrative papers of the same type

Paper A

Multiple choice

Short answer

Paper B

Multiple choice

Short answer

Same section order, different items

Shared structure

Section order and item types
can recur across papers.

Counts and topic or difficulty
targets can vary by request.

Reusable blueprint

Define section order and
item types as rules.

Set counts and coverage for
each request before drafting.

The same blueprint can guide drafting and checking across comparable requests.

# Slide 8

From Patterns to Abstraction

03   ABSTRACTION

The blueprint turns recurring features into configurable rules for a class of exam requests.

ASTRA  |  CT proposal

8

L2

E = Φ(T, K; θ)

Φ maps each request and its rules to an exam package.

T

Teacher inputs

K

Application knowledge and database

θ

Configurable blueprint rules and constraints

E

Generated exam package

Keep

Section order and item types
Topic and difficulty targets
Scoring and required output fields

Abstract away

Exact wording of past questions
Year and school identifiers
Decorative layout details only;
retain meaningful layout relationships

The same mapping can serve different requests by varying the inputs and blueprint constraints.

# Slide 9

From Exam Abstraction to a Workflow

04   ALGORITHMIC DESIGN

The abstraction defines what an exam package contains. We now arrange the work needed to turn teacher inputs and application knowledge into that package.

ASTRA  |  CT proposal

9

L2

Teacher input

Request, matrix and
optional references

Process input

Usable requirements,
source content and findings

Create exam

Plan what to test,
then draft and check

Return package

Paper, teacher key,
explanations and findings

APPLICATION INPUTS

Relevant knowledge, profiles, curriculum metadata and rules

Application data supports input interpretation and exam creation; teachers do not have to supply everything.

The order is now clear. Each box still hides a different problem that we must solve.

# Slide 10

Decomposing the Exam Workflow

01   DECOMPOSITION

Capturing a request, interpreting its files and creating an exam are distinct jobs. Shared exam records and teacher support keep their results connected.

ASTRA  |  CT proposal

10

L2

Product Wrapper — teacher support

Workspace, AI assistant, saved work and teacher decisions

TEACHER INPUT

Teacher interaction

Capture requests
and supplied files

PROCESS INPUT

Input Processing

Recover requirements,
source content and gaps

CREATE EXAM

Exam Creation

Turn requirements into
questions, keys and checks

RETURN PACKAGE

Teacher review

Inspect, revise,
approve and export

Teacher support saves progress, shows findings, records decisions and returns revisions to the work they affect.

Exam Modeling — shared record

Keep each question linked to its requirements, sources, answer, solution and review status after edits.

Open one stage at a time. We reveal Planner and Generation/Verification when we zoom into Exam Creation.

# Slide 11

Input Processing: From Files to Evidence

01   DECOMPOSITION

We zoom into Process input: recover what the teacher wants, what each file contributes, and what remains unread or uncertain.

ASTRA  |  CT proposal

11

L2

Teacher input

Process input

Create exam

Return package

Shared exam record   |   Teacher support spans the workflow   |   YOU ARE HERE: Input Processing

TEACHER INPUT

Request
Exam matrix
Sample paper
Knowledge references

INPUT PROCESSING

Identify each file’s purpose
Read content and structure
Record gaps and conflicts

TO EXAM PLANNING

Structured requirements
Content with its file/page
What was read and what was not

This shows what planning needs, not a separate application call for every box.

The handoff preserves each file’s purpose, recovered content and anything still unknown.

# Slide 12

The Shortcut: One LLM Reads Every File

INPUT PROCESSING

A well-instructed model may keep roles separate. The shortcut still asks one call to recover layouts, interpret content and resolve exam constraints together.

ASTRA  |  CT proposal

12

L2

Prompt + all raw files

One AI model (LLM)

One model-based interpretation

Teacher provides | Its job | Risk when roles are mixed
Exam matrix | Counts, topics, difficulty and scoring requirements | Rows can lose which requirement belongs to which question.
Sample paper | Examples of wording and question form | Its topics or answers may be mistaken for binding requirements.
Reference material | Subject knowledge and supporting context | Irrelevant, incorrect or out-of-scope content can distract the model.

Routing sets limits on pages, attempts and reading cost. Whether it improves results needs the matched-file test.

Decision: We do not use one LLM for every raw file; comparative benefits still need measurement.

# Slide 13

Recognizing Input Roles and Reading Complexity

02   PATTERN RECOGNITION

We classify both purpose and recoverability. Start from the teacher’s stated use; one file can contain a matrix, questions and reference content.

ASTRA  |  CT proposal

13

L2

Document role | Directly recoverable text/structure | Scan, complex layout or visual content
Matrix: requirements | CSV rows retain question addresses and constraints. | A scanned grid may need layout reading; a blurred cell stays unknown.
Sample: form and style | Text questions illustrate wording and item types. | Diagrams and shared passages need their relationships preserved.
Reference: knowledge | Searchable passages retain source/page locators. | Scanned formulas/figures may need text recognition (OCR) or visual interpretation.

Pattern: Across matrices, samples and references, we repeatedly encounter direct text/table recovery or content needing layout/visual interpretation. Preserve the document’s role in either case.

Document role and reading difficulty are separate decisions; extension alone cannot determine the route.

# Slide 14

What Input-Core Development Taught Us

DESIGN ITERATIONS

Development observations motivate the safeguards: preserve individual requirements, report incomplete reads, identify requested content and separate plan status from reading coverage.

ASTRA  |  CT proposal

14

L2

Development observation | What it shows | Design response
Matrix replay retained 40 question/statement requirements | A check must inspect individual requirements, not only the total. | Preserve addresses, requirements and conflicts.
Ten image replies included four partial reads; the requested-content step timed out | Receiving a reply does not prove complete reading or scope understanding. | Track coverage, limit recovery attempts and retain unresolved findings.
All 199 pages were indexed, but the requested content remained unresolved | A page index alone does not identify the content the teacher requested. | Identify the requested content before using it as plan evidence.
A draft plan could be formed while input gaps stayed flagged | A proposed plan can exist while its source evidence is incomplete. | Report plan completeness and reading gaps separately.

Development observations from the input/planning core used by ASTRA. Sources and scope are in the notes.

More text, more replies or more indexed pages do not by themselves establish a faithful input plan.

# Slide 15

Routing Each File to a Suitable Reading Path

04   ALGORITHMIC DESIGN

We derive a route from the two axes: preserve readable structure, use bounded interpretation where needed, and carry source identity and findings forward.

ASTRA  |  CT proposal

15

L2

Purpose +
requested content

File identity;
reading limits

Directly
recoverable?

Native text /
structured-table reader

OCR/layout +
bounded visual reading

Extract by role

Constraints, examples
and knowledge
with source locators

Yes

No /
partial

Information for planning

Role, addressed requirements, source/page IDs, recovered content, reading coverage and unresolved findings

Read selected content within the stated limits. If its scope is unclear, retain that uncertainty; do not substitute other material.

Different purposes need different treatment; different reading conditions need different readers; gaps stay visible.

Anything still unread stays unknown. Record what was read, what was not and where each result came from.

# Slide 16

What the Routed Reader Should Return

WORKED EXAMPLE

Consider a new, illustrative Chemistry request. Each file’s reading condition changes the action and the information passed to planning.

ASTRA  |  CT proposal

16

L2

Illustrative request: “Create a medium-difficulty Chemistry exam on organic chemistry. Follow the matrix and use the sample for style.”

Input condition | Reading action | What planning receives
Scanned matrix; Q08 difficulty remains illegible | Read the grid and preserve cell links; leave the illegible value unknown. | Twelve question rows, recovered requirements and a specific Q08 finding.
Sample PDF with text and a shared-question layout | Recover wording and preserve which questions share the material. | Examples of form/style, without adding binding counts or topics.
Relevant Chemistry passages are recoverable | Read the selected passages and retain their page references. | Supporting subject material traceable to its source.

CONCEPTUAL SOURCE AND CANDIDATE VALUES — NOT A CAPTURED APP RESPONSE

SOURCE: UNKNOWN

Q08 difficulty cannot be read from the matrix.

PLAN: COMPLIANCE UNRESOLVED

An overall “medium” request does not determine Q08’s level.

Report “Q08 matrix compliance unresolved,” even if every draft-plan field has a value.

# Slide 17

Evaluating the Input Processor

EVALUATION

This is the evaluation plan. Compare both routes on the same new files; measure information preservation before claiming a time or cost benefit.

ASTRA  |  CT proposal

17

L2

Check | What to measure | What would count as a failure
Role fidelity | Requirements, sample features and subject facts stay in their correct roles. | A sample answer or topic becomes an unrequested requirement.
Reading fidelity | Human-checked fields by reading condition. Q08: correctly reporting “unread” preserves the gap. | A guessed Q08 level is labelled as recovered from the blurred matrix cell.
Honest plan and reading status | Keep unread source values, plan suggestions, findings and checks for required plan fields distinct. | A filled-in draft plan is treated as proof of complete reading or matrix compliance.
Efficiency after fidelity | Model calls, tokens, elapsed time and cost on matched inputs. | An apparent saving is achieved by silently dropping required information.

Use files not used to design the route, include failures, and separate results by purpose and reading condition.

A cheaper route wins only after it preserves requirements, source meaning and visible gaps.

# Slide 18

Opening Create Exam: plan, then produce

Input Processing supplies a candidate with findings. Create Exam now opens into two responsibilities.

L4

18

Planning decides what to create; the pipeline produces and checks the actual items.

Could one model generate the entire paper and key in one call?

User workspace + assistant — interaction throughout

Input

Process input

Create Exam

Planner / Knowledge Retrieval

Generation / Verification

Return package

Shared ExamModel: requirements · question identities · sources · keys · review state

Candidate input:
content + findings

CREATE EXAM

Planner /
Knowledge Retrieval

Generation +
Verification

Question plan + selected source context

Package for
review + approval

Functional split: current brief + source-context matrix. Planning is a responsibility, not a claimed extra agent class.

# Slide 19

Why not generate the whole paper at once?

A single call is the simplest baseline. A finished paper still needs independent checks.

L4

19

One-call generation was tested as a baseline and was not chosen as the final design.

Would repeated requests to improve the draft solve this?

User workspace + assistant — interaction throughout

Input

Process input

Create Exam

Planner / Knowledge Retrieval

Generation / Verification

Return package

Shared ExamModel: requirements · question identities · sources · keys · review state

Plan +
selected sources

One model call
Paper + proposed key

What independently
checks the result?

Context load

Structure, topics, sources,
items and keys compete.

Dependent checking

The same author supplies
the proposed answers.

Format ≠ correctness

A printable paper can still
contain a wrong answer.

Historical ASTRA baseline: 50/66 reported correct · three 22-item calculus papers

Evidence: report e1d7af28, historical baseline row. Reported labels; not a new run or a universal model error rate.

# Slide 20

Why generic reprompting is not enough

“Make it better” requests another draft, but supplies no located defect or test of the repair.

L4

20

A useful repair needs a specific issue, evidence and a check after the change.

How does formal exam production divide these responsibilities?

User workspace + assistant — interaction throughout

Input

Process input

Create Exam

Planner / Knowledge Retrieval

Generation / Verification

Return package

Shared ExamModel: requirements · question identities · sources · keys · review state

Draft

Current questions
and proposed keys

Generic feedback

“Make it better.”
“Make no mistakes.”

Revise

Another version
of the draft

Which question?     Which defect?     What would count as fixed?

Illustrative alternative, not a located ASTRA experiment. Structured self-feedback is a separate method: Self-Refine (2023).

# Slide 21

From exam-committee tasks to agent roles

Documented formal exam production separates writing, candidate-perspective solving, revision and approval.

L4

21

Separate the jobs first; then define the information each job needs.

What context helps the author, and what should stay out of a blind solve?

User workspace + assistant — interaction throughout

Input

Process input

Create Exam

Planner / Knowledge Retrieval

Generation / Verification

Return package

Shared ExamModel: requirements · question identities · sources · keys · review state

Write questions +
mark scheme

Composer

Attempt the paper
as a candidate

Blind Solver

Revise and
check the paper

Reviewer

Approve the
final paper

Human approver

Illustrator: realize requested visuals

ASTRA adds this computational task split.

Deterministic checks: schema · counts · identity · visual coverage

Precedent: Cambridge paper-production transcript; OCR Scrutineer guide pp. 3–4. Arrows map responsibilities, not runtime order.

# Slide 22

Composer: turn the plan into an item

The plan fixes what to assess; selected references support construction, including a proposed key.

L4

22

Knowing the intended answer can help construction; all needed student givens must still be printed.

What information does the drawing task actually need?

User workspace + assistant — interaction throughout

Input

Process input

Create Exam

Planner / Knowledge Retrieval

Generation / Verification

Return package

Shared ExamModel: requirements · question identities · sources · keys · review state

Context field / packet | Why the job needs it
Ordered slots + requirements | Bind topic, objective, level and question ID.
Selected knowledge + examples | Support subject content and calibrate style.
Output schema + feedback | Separate student content, private keys and visual requests.

SCOPED OUT

Other sections’ slots and
part-specific reference text.

OUTPUT / CHECK

Item + private key/solution;
visual request; shape/ID checks.

Source: runtime 3cd28cd · thpt/agents.py:171–202,264–294; thpt/models.py:80–127.

# Slide 23

Illustrator: realize explicit visual facts

Visual authoring is its own task: turn specified mathematical data into an editable drawing.

L4

23

The visual request must supply the facts; a renderable drawing is not proof of a correct one.

Should the solver receive the same authoring context?

User workspace + assistant — interaction throughout

Input

Process input

Create Exam

Planner / Knowledge Retrieval

Generation / Verification

Return package

Shared ExamModel: requirements · question identities · sources · keys · review state

ILLUSTRATIVE VISUAL REQUEST

question_id: P1-1

stem: Use triangle ABC.

description: A(0,0), B(3,0),
C(0,2); join A–B–C–A.

Why: bind the item, labels and geometry.

EDITABLE DRAWING

A

B

C

Same supplied geometry;
no invented mathematical facts.

WITHHELD

Private key + solution
Authoring references

OUTPUT / CHECK

TikZ / variation-table data
ID coverage + code checks

Illustrative values; actual packet fields. Runtime 3cd28cd · thpt/orchestrator.py:178–196; thpt/agents.py:320–354.

# Slide 24

Blind Solver: derive from the student task

Hide the key, but retain the passages, visuals and printed conditions needed to solve.

L4

24

Blinding removes private answer cues; it must not remove information a student legitimately receives.

What happens when a necessary condition is only in the author’s private context?

User workspace + assistant — interaction throughout

Input

Process input

Create Exam

Planner / Knowledge Retrieval

Generation / Verification

Return package

Shared ExamModel: requirements · question identities · sources · keys · review state

AUTHOR RECORD

id: P1-1

stem: What is 2 + 3?

choices: {A: 5, B: 6,
C: 7, D: 8}

answer: A
solution: 2 + 3 = 5

STUDENT VIEW

id: P1-1

stem: What is 2 + 3?

choices: {A: 5, B: 6,
C: 7, D: 8}

statements: []

+ required drawings, attached separately

WHY KEEP THIS?

Defines the task, options
and legitimate student givens.

WHY HIDE THE KEY?

Require an independent derivation;
flag ambiguity or missing data.

Return: answer + reasoning + status

Constructed packet values; actual projection. Runtime 3cd28cd · thpt/rendering.py:102–106. Student data, not a PDF image.

# Slide 25

A hidden condition can leave two valid options

Constructed example: the author intends x > 0, but that condition is missing from the printed item.

L4

25

Check the visible task and all printed instructions before attributing a disagreement.

If the answers differ, which part actually needs repair?

User workspace + assistant — interaction throughout

Input

Process input

Create Exam

Planner / Knowledge Retrieval

Generation / Verification

Return package

Shared ExamModel: requirements · question identities · sources · keys · review state

PRIVATE AUTHORING

Intended: x > 0
Proposed key: A

WITHHELD FROM SOLVER

PRINTED STUDENT ITEM

Which value satisfies x² = 9?

A: 3       B: −3
C: 0       D: 1

BLIND CHECK

3² = 9
(−3)² = 9

Ambiguous:
two valid options

A mismatch is a reason to investigate. It is not proof that the writer is wrong.

Constructed teaching example, not an observed ASTRA failure. Check whether a printed shared instruction supplies x > 0.

# Slide 26

Reviewer: diagnose before choosing a repair

A mismatch can come from the question, key or solve. Inspect both attempts before choosing a repair.

L4

26

Repair the attributed defect; retain uncertainty when the evidence does not identify its owner.

Now that the jobs are clear, what order must their work follow?

User workspace + assistant — interaction throughout

Input

Process input

Create Exam

Planner / Knowledge Retrieval

Generation / Verification

Return package

Shared ExamModel: requirements · question identities · sources · keys · review state

Context field / packet | Why the job needs it
Full item + Writer key/solution | Check the printed problem and the proposed answer.
Independent solve + reasoning | Recalculate; distinguish Writer error from Solver error.
Matrix + drawings / student source | Check requirements, scope and source consistency.

ACCESS BOUNDARY

Writer key is visible here.
Raw rag_evidence is omitted.

OUTPUT / CHECK

Located issue + evidence;
Writer / Solver / unknown target.

Source: runtime 3cd28cd · thpt/agents.py:448–472; thpt/orchestrator.py:198–215; thpt/repairs.py:23–69.

# Slide 27

Define the dependencies before the schedule

First write a sequential reference algorithm. Keep each section or shared-stimulus group intact.

L4

27

Draft before drawing, required content before solving, all units before whole-paper review.

Must the next section wait while this section is being illustrated or solved?

User workspace + assistant — interaction throughout

Input

Process input

Create Exam

Planner / Knowledge Retrieval

Generation / Verification

Return package

Shared ExamModel: requirements · question identities · sources · keys · review state

Next intact
work unit

Compose +
structure checks

Required visuals +
handoff validation

Blind solve +
coverage check

Repeat for each intact section / shared-stimulus group

Merge all units

Review once

If flagged: bounded repair
+ affected checks

Human review
+ approval

Skip visual work only when none is required. Unresolved findings remain visible.

Conceptual sequential reference, not a measured trace. Source dependencies: runtime 3cd28cd · thpt/orchestrator.py:375–498.

# Slide 28

Overlap independent units, preserve their order

Like CPU instructions in different stages, separate exam units can progress at the same time.

L4

28

Overlap independent units; preserve each unit’s D → V → S and the whole-paper review barrier.

Does the recorded configuration comparison show a useful reduction in whole-paper time?

User workspace + assistant — interaction throughout

Input

Process input

Create Exam

Planner / Knowledge Retrieval

Generation / Verification

Return package

Shared ExamModel: requirements · question identities · sources · keys · review state

D Draft · V Required visuals / validation · S Blind solve

Fully serial reference — conceptual

Unit A

D

V

S

Unit B

D

V

S

Unit C

D

V

S

Dependency-preserving overlap — illustrative

Unit A

D

V

S

Unit B

D

V

S

Unit C

D

V

S

Illustrative slots, not seconds. After all units: merge → Review → bounded repair/checks → human review. Runtime 3cd28cd.

# Slide 29

Evaluate usability before speed and cost

First define what a usable exam must pass; then compare the cost of reaching it.

L3

29

Choose on quality first; measure missed errors as well as review noise.

Next: what did the one-shot baseline achieve under these criteria?

CREATE EXAM  ›  GENERATION & VERIFICATION  ›  EVALUATION

0

Required format + PDF

Hard gate: 3/3 format/PDF checks

1

Accuracy + preservation

Target ≥95%; zero regressions

2

Detection + review noise

Find wrong items; minimize false alarms

3

Latency + resources

Match boundaries and complete usage

Criteria are policy; the next slides show the reported observations.

Source: D0 Part 0 / table 1. These are project selection rules; 3/3 refers to this small test.

# Slide 30

One-shot format success still needed verification

The historical Haiku 5.5 comparison adds separated roles, new prompts and checks together.

L3

30

The role-based pipeline improved the reported result; context causality was not isolated.

Next: does adding another verification pass repair the right items?

CREATE EXAM  ›  GENERATION & VERIFICATION  ›  EVALUATION

Reported correct answers (out of 66)

Check | One-shot → roles
Format + PDF | 3/3 → 3/3
Wrong items flagged | N/A → 7 of 8
Correct items flagged | N/A → 9 (FP)

Mean time through PDF: 93.3 s → 193.1 s

R1 §3.3, H5.5 Baseline / Sequence L0 • 3 × 22 questions per arm • historical contracts

# Slide 31

Repair the responsible stage, then re-check

The reported old loop declined; v2 routes a finding to Solver or Writer and preserves untouched items.

L3

31

Targeted v2 reported +12 fixes across six papers, with zero observed regressions.

Next: what does zero false alarms actually tell us about the remaining errors?

CREATE EXAM  ›  GENERATION & VERIFICATION  ›  EVALUATION

Reported correct answers (out of 66 per configuration)

False positives

v1 Sequence: 9 → 19

v1 Parallel: 5 → 18

v2 Sequence: 4 → 2

v2 Parallel: 1 → 0

Solver fault → re-solve. Writer fault → targeted rewrite + blind re-check.

R1 §§3.1–3.3 • H5.5 • 66 items per row history. Historical and v2 contracts differ.

# Slide 32

Zero false alarms still left one silent error

Inspect all outcomes for Haiku 5.5 v2 Parallel + repair: three papers, 66 top-level questions.

L3

32

A quiet review screen is useful only when missed errors remain visible.

Next: compare waiting time after fixing the measurement boundary.

CREATE EXAM  ›  GENERATION & VERIFICATION  ›  EVALUATION

65 / 66

Reported correct questions

98.5% in this small sample

0 / 65

Correct items falsely flagged

Zero false positives (FP)

1 / 1

Wrong item left unflagged

A residual silent error

The remaining wrong item received no warning.

Lower review noise and reliable error detection are separate objectives.

R1 §3.1 final Parallel L1 / §5 residual item • 65 correct + 1 wrong = 66 • source-reported labels

# Slide 33

Overlap independent sections to reduce waiting

Measure time through PDF; preserve each section's drafting, visual and solving dependencies.

L3

33

Report 16.8% lower elapsed time; do not convert it into a throughput claim.

Finally: can these measurements choose between different models?

CREATE EXAM  ›  GENERATION & VERIFICATION  ›  EVALUATION

Mean elapsed seconds per paper (through PDF)

16.8% lower

Both final arms: 65/66
Three papers per arm

Sequence already overlaps Solver;
earlier-stem context also differs.

Section dependency: draft → required visuals/checks → blind solve

R1 §3.1 final v2 rows / §4 clock • runtime 3cd28cd • whole-paper latency; sustained throughput unmeasured

# Slide 34

Select a configuration within fair boundaries

Suite B measures full papers. Suite A's Opus pipeline starts from frozen Composer drafts.

L3

34

These results support a configuration choice, not a universal model ranking.

Return to the algorithm: preserve checks, evidence and final human approval.

CREATE EXAM  ›  GENERATION & VERIFICATION  ›  EVALUATION

SUITE B · FULL FLOW

SUITE A · POST-COMPOSER

Draft

Check + repair

PDF

Frozen draft

Verify / flag

≠

Haiku 5.5 · v2 parallel + repair

65/66 correct · 186.2 s

161,344 reported tokens / paper

Three full-paper outcomes; seed 101 resumed.

Opus 5.5 · medium · parallel L0

53/66 fixed · 84.1 s

69,946 tokens; Composer excluded

Supplied only; no matched Opus v2 arm.

Keep Haiku 5.5 v2 as the current candidate; no matched model, effort or cash-cost winner is established.

R1 §3.1 final v2 row • D0 scope / table5 Opus Parallel L0 (supplied only; primary report not located)

# Slide 35

From an exam brief to a reviewable paper

Exam authors need accurate, well-structured assessments. Writing and checking take time, and AI can still make mistakes.

L1

35

ASTRA turns a request into a structured draft for the user to inspect.

Next: define the complete inputs, outputs and constraints.

THE NEED

Exam authors must balance scope, question structure, answer quality and clear explanations. A draft needs review before the user decides whether to approve it.

REQUEST

“Create a medium-difficulty THPT Mathematics exam with 22 questions and a 90-minute duration.”

RECEIVE

A structured draft paper for the user to inspect.

Prepared ASTRA demo fixture · mathematics paper preview · illustrative, not a live generation result
