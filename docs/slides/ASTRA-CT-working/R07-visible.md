# Slide 1

ASTRA

CS252 Computational Thinking

Group 1 · Trial and Success

# Slide 2

From an exam brief to a reviewable paper

Exam authors need accurate, well-structured assessments. Writing and checking take time, and AI can still make mistakes.

L1

2

2

ASTRA turns a request into a structured draft for the user to inspect.

Next: define the complete inputs, outputs and constraints.

THE NEED

Exam authors must balance scope, question structure, answer quality and clear explanations. A draft needs review before the user decides whether to approve it.

REQUEST

“Create a medium-difficulty THPT Mathematics exam with 22 questions and a 90-minute duration.”

RECEIVE

A structured draft paper for the user to inspect.

Prepared ASTRA demo fixture · mathematics paper preview · illustrative, not a live generation result

# Slide 3

Given a user request, produce a reviewable exam package

Formal problem definition • user and application inputs stay distinct

L1

3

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
AnswerKey
Findings + approval decision

KEEP IN THE ABSTRACTION

User intent and explicit values; matrix addresses/groups; question format, topic, difficulty and score; visual identity; source locators; question–key identity; review findings, version relationship and approval state.

SET ASIDE FOR THIS PURPOSE

File extension, page layout, school/year cosmetics and transport details when comparing the logical model. Keep them available for rendering, provenance and other checks; set aside does not mean delete.

I/O boundaries: intake → structured content; planning/retrieval → constrained slots; generation/checking → linked questions, keys and findings. The wrapper carries review/edit/approval decisions across them.

# Slide 7

Recurring patterns in exam authoring

Exam authors often reuse section layouts, question counts and durations in standard exams.

Users frequently upload and revise reference materials and matrices in different file formats.

Questions commonly use multiple-choice, true/false, short-answer and shared-passage group formats.

# Slide 8

From recurrence to retained abstractions

Exam authoring synthesizes knowledge
within relatively stable templates.

From repeated exam structures, retain a blueprint:
section order, counts, duration and marks.

From varied files, retain structured source content:
meaning, addresses, figures, provenance and gaps.

From recurring item shapes, retain linked question records:
format, group, key and review state.

# Slide 9

A Chemistry example makes abstraction concrete

From two papers with 2 multiple-choice items and 1 short answer,
retain that blueprint; set aside the old item wording.

From the same Chemistry reference in PDF and DOCX,
retain CH₃COOH, table links and source; set aside the file type.

From different multiple-choice questions about compounds,
retain item, group and key links; set aside display layout.

# Slide 10

Connect the input to a reviewable result

Input

User + app

Process Input

Scope + sources

Create Exam

Draft + checks

Return

Package + findings

A returned draft still needs the user’s review.

# Slide 11

Place responsibilities on the workflow

Wrapper: keep state; guide, review, edit, approve and export.

Input

User + app

Process Input

Interpret inputs

Create Exam

Keep closed here

Return

Linked result

Planning + retrieval: choose targets and relevant evidence.

Generation + verification: create items; check answers and rules.

Shared Exam Model: preserve question, key, group and source links.

# Slide 12

One exam is a structured object, not a bag of questions

Exam Modeling begins with the relationships that make a paper an exam

12

12

Model the relationships that make a paper an exam, not only the list of stems.

CONCRETE SHARED PASSAGE

A laboratory sample contains ethanoic acid.
The author asks users to identify the functional group
and interpret the titration result.

Constructed illustration — not an official sample or live output.

PROPOSED COMPOSITE-INSPIRED MODEL

Paper

Section

SharedStimulusGroup?

Question

Question

PRESERVE THE LINK

Q1: functional group
Q2: titration interpretation

Both questions retain the shared passage, group boundary and their own IDs. A flat list can lose that relationship.

# Slide 13

Scope profiles decide what a paper may contain

A shared structure still needs an explicit exam-family rule set

13

13

The paper chooses a profile; the profile chooses which question behavior is legal.

Profile | Grounded format fact | Modeling consequence
THPT 2025 objective formats | Up to three objective formats; language exams use MCQ; true/false has four statements; short-answer is a final response. | Allow format-specific rules. Do not force all three formats into every paper.
V-ACT 2026 | 120 questions, 150 minutes, paper-based MCQ; sample instructions use four choices and one correct answer. | Profile is 120 MCQ, not a mixture of MCQ, true/false and short-answer.
Other / user-created profile | No universal format is established by this source set. | Keep allowed formats, timing and answer encoding explicit; do not borrow defaults silently.

A profile is proposed rule data: allowed formats + sections + timing + scoring + answer encoding.

# Slide 14

One question contract, different format strategies

Share identity and provenance; specialize how each format creates and checks an answer

14

14

Share the question's identity and evidence; specialize the behavior that creates and checks its answer.

PROPOSED COMMON CONTRACT

QuestionContract = { id, section, group?, topic, level, score, stem, visual?, source_links, format, answer_shape }

Same purpose-level fields; no single answer encoding is forced.

MCQStrategy

4 options
exactly 1 correct

TrueFalseStrategy

4 statements
4 truth values

ShortNumericStrategy

profile-specific
numeric encoding/length

The selected profile chooses the compatible strategy.

# Slide 15

A designed MCQ makes its checks visible

One constructed question shows the contract, plausible error targets and type-specific validation

15

15

A type-specific strategy makes intended reasoning, error targets and validation inspectable.

CONSTRUCTED MCQ — DERIVATIVE

If f(x) = x³, what is f′(2)?

A. 8     B. 6     C. 4     D. 12

Correct: D. 12, because f′(x) = 3x².

Option | Designed error target | Strategy check
A — 8 | Evaluate f(2), not f′(2) | Re-derive and reject mismatch
B — 6 | Use 3x instead of 3x² | Re-derive derivative
C — 4 | Omit coefficient 3 | Compare exact numeric result
D — 12 | Correct derivative + substitution | Confirm exactly one match

Designed error targets are not measured student frequencies.

# Slide 16

Input Processing: from mixed files to usable evidence

We zoom into Process input: understand what the user wants, what each file contributes, and what remains uncertain.

16

16

Input processing is a meaning-and-evidence problem, not a file-upload step.

USER INPUT

request + files

PROCESS INPUT

meaning + evidence

CREATE EXAM

plan, retrieve, generate, check

RETURN

reviewable package

The question inside this box

Can we preserve the user's requirements and the useful parts of each source
without pretending that every page was read equally well?

Input Processing → planning receives usable evidence, source identity and honest gaps.

# Slide 17

The obvious shortcut: send every raw file to one LLM

The shortcut is easy to describe, but one call must recover layout, interpret content and enforce different kinds of authority at once.

17

17

We reject the mixed raw-file call as the final strategy because it hides roles, structure and reading limits.

PDF

MATRIX

sets
requirements

PDF

SAMPLE

shows
form

PDF

REFERENCE · knowledge

ONE LLM CALL

read everything
interpret everything
resolve everything

Large / irrelevant pages

Rows and groups flatten

Example looks like a rule

Cost and limits disappear

A prompt can mention the roles, but it does not make the recovered structure or coverage observable.

# Slide 18

Exam files repeat jobs and reading conditions

Exam files often have different jobs and reading conditions,
even when they share the same format.

Matrix · PDF
Q08: topic unclear
Scanned table

Sample · PDF
Section / item shapes
Readable text + images

Reference · PDF
Formula + figure
Readable + scanned pages

# Slide 19

History changed the design: preserve rows, bound reading, expose gaps

Earlier subsystem work is valid design history adopted by ASTRA; it explains the safeguards without becoming a new benchmark.

19

19

More text or more indexed pages did not by themselves establish faithful scope.

1

MATRIX

8 → 40

Keep addresses and
report conflicts

2

IMAGES

10 returned
4 partial

Carry coverage
and partial status

3

BOOK

199 indexed

Index ≠ semantic
scope

4

PLANNER

flags continue

Candidate status ≠
source completeness

One inherited policy matters here: a finding can travel with a candidate; final structural readiness is checked separately.

# Slide 20

Routing each file: light inspection → suitable reader → honest handoff

The observed role × condition pattern becomes a branching algorithm; the route preserves source identity and makes unknowns visible.

20

20

Use the lightest reader that can recover the needed structure; do not turn a gap into a fact.

1  ROLE + LIMITS

designation +
light inspection

2  RECOVER

text / table /
layout / visual

3  EXTRACT

role fields +
source locators

4  HAND OFF

content + coverage + findings

If readable enough

Native text / table reader
→ structured requirements
→ selected evidence

If complex or partial

OCR / layout / bounded visual
→ recovered parts + coverage
→ unknowns stay attached

Planning may form a candidate
from usable teacher scope

unknown file value ≠ plan estimate
outer readiness check stays separate

# Slide 21

Worked example: Chemistry files become a flagged candidate

One request shows the handoff: matrix constraints, sample form and reference knowledge keep separate identities.

21

21

A candidate can be useful without pretending that an unread matrix value was recovered.

“Create a medium-difficulty Chemistry exam on organic chemistry. Follow the matrix and use the sample for style.”

PDF

MATRIX

12 rows
Q08 level unread

PDF

SAMPLE

form +
group layout

PDF

REFERENCE

selected
Chemistry pages

CANDIDATE PACKET

requirements: 12 rows
examples: form only
evidence: selected pages

Q08 difficulty: UNKNOWN

If planning writes “medium” for Q08, label it as a provisional estimate from teacher scope — never as recovered matrix content.

# Slide 22

Evaluate meaning first, then evaluate efficiency

The route is a design hypothesis. Compare it on matched files, with role fidelity and honest gaps before cost or time.

22

22

A cheaper or faster reader is useful only after it preserves requirements, source meaning and visible uncertainty.

1

ROLE

Did a matrix stay a
requirement?

2

READING

Were rows, groups,
figures and formulas kept?

3

HONEST GAPS

Is unknown still
unknown?

4

EFFICIENCY

Only now: calls,
time, cost

Matched files + human-checked expected fields + explicit partial cases

# Slide 23

Opening Create Exam: plan, then produce

Input Processing has supplied a candidate. Now open the next responsibility.

23

23

Planning decides what to create; the pipeline produces and checks it.

First: how should planning choose coverage and relevant evidence?

Workspace + assistant support the whole process

Candidate
input

CREATE EXAM

Plan +
retrieve

Generate +
verify

Question plan + selected evidence

Package for
review

Shared ExamModel connects the stages.

# Slide 24

Plan coverage before asking AI to write

Create Exam opens here: plan what each question tests before drafting its wording.

L3

24

24

Plan requirements and dependencies first; wording comes later.

Next: which source evidence should accompany each planned question?

INSIDE CREATE EXAM

Planning + Retrieval

Question coverage + selected
evidence

Generation + Verification

Draft + independent solving +
review

Example plan excerpt — illustrative, not a recorded run

I.1 · apply a rule

Two draws, with replacement:
P(both red).

I.2 · use a complement

Same experiment: P(at least
one blue).

Shared stimulus
3 red + 2 blue
Do not split it away.

Design model: common Exam Model spans both stages; the planner adapter was branch-only at the reviewed snapshot.

# Slide 25

Keep the conditions with the selected evidence

The plan states what to test; retrieval must preserve the rule and its conditions.

L3

25

25

Relevant evidence includes conditions and provenance, not just matching words.

Next: can authors find it without knowing the library’s subject/grade labels?

ILLUSTRATION — NOT A REAL CORPUS ITEM

Candidate A · matches

“Replace the ball after each draw.”
The composition stays the same;
draws are independent.
Locator: Illustration A, §2

B · reject

“Do not replace the first
ball.”
The second-draw
probability changes.
Do not attach it to I.1
unchanged.

Select by
objective +
conditions

Send I.1: 3R/2B + replacement + rule + source locator → P(RR) = 9/25

Source inspection: RAG is selected by part/slot; untagged supplementary references can still reach every part.

# Slide 26

Topic-first search removes a label barrier

Replace required library labels with topic search and optional source filters.

L3

26

26

The demonstrated gain is less label entry—not a higher maximum hit rate.

Next: finding the topic does not yet supply a complete authoring packet.

CHART: {'categories': ['Old · topic only', 'Old · correct labels', 'Topic-first · topic only'], 'series': [{'name': 'Reported value', 'values': [1.0, 31.0, 31.0]}]}

1/31 → 31/31

With topic-only wording.
The fair labeled baseline
is also 31/31.

30 old gaps: 27 missing
subject, 3 missing grade.

Same 31 queries, corpus, hybrid ranking, k=5 and relevance targets. A hit = ≥1 expected source among the first five.

# Slide 27

Topic Packs provide a fuller writing packet

Compare flat snippets with a structured packet for the question’s topic and task.

L3

27

27

Measure usable source coverage—and report longer context and false admissions.

Next: even complete evidence can still lead to near-identical questions.

Curriculum precision (%)

CHART: {'categories': ['Flat hybrid', 'Structured Topic Pack'], 'series': [{'name': 'Reported value', 'values': [45.7, 90.32]}]}

Mean of per-case curriculum-ID match fractions;
31 positive cases with expected curriculum IDs.

FOUR EXPECTED REFERENCE COMPONENTS

Knowledge

Question patterns

Examples

Common mistakes

Expected aspects: 1/4 → 4/4

Trade-off: ~269 → ~8,588 context characters.
One of eight gap cases still admitted incorrectly.

Reported E-R2: 40 Math cases (32 positive, 8 gaps). Precision is not answer accuracy. Source: ASTRA RAG report §3.

# Slide 28

Control variation across compatible dimensions

More examples may still invite imitation. Choose the dimension to change.

L3

28

28

Vary an authorized dimension; recompute and recheck every affected answer.

Next: who supplies enough candidate variations without writing each one by hand?

DESIGN RATIONALE — NO DIVERSITY BENCHMARK

KNOWLEDGE

Probability

OPERATION

Direct / complement

REPRESENTATION

Urn / tree / graph

CONDITION

Replacement / none

Choose compatible combinations; retain the planned objective and shared conditions.

Base / new numbers

3R/2B, replace: P(RR) = 9/25
4R/1B, replace: P(RR) = 16/25
Same multiply-probabilities
method.

Change the task

3R/2B, replace:
P(at least one blue) = 16/25
Now use a complement.

Change a condition

3R/2B, do not replace:
P(RR) = 3/10
Now the draws are dependent.

# Slide 29

Use LLMs to propose, then verify variants

Consider LLM-assisted candidates instead of hand-authoring every possible variant.

L3

29

29

Automate candidate drafting, not the definition of what counts as valid.

Next: Generation + Verification receives planned constraints and selected evidence.

DESIGN PROPOSAL — LABOR SAVINGS NOT MEASURED

1 · Preserve the guide

Keep scope, conditions,
source and rights.
Allow an inverse question
only if the plan permits it.

2 · LLM candidate

Five balls; unknown red count
r.
Two draws, with replacement.
P(two red) = 9/25. Find r.

3 · Acceptance checks

r is an integer, 0 ≤ r ≤ 5.
(r/5)² = 9/25 → r = 3.
Check plan + solve
independently.

Instead of: hand-author every variant or keep adding full samples.

Test: validity · correct answers · reasoning variety · near duplicates · revision time

# Slide 30

Why not generate the whole paper at once?

A single call is the obvious baseline. Export success does not establish correct content.

30

30

One-call generation was tested, then rejected as the final design.

Would repeated requests to improve the draft solve this?

Plan +
sources

One model call

Paper +
proposed key

One context juggles many constraints.

The author’s key is not an independent check.

50/66 reported correct · three 22-item calculus papers

# Slide 31

Why generic reprompting is not enough

Consider another obvious loop: request a new draft with generic criticism.

31

31

Repair needs a located issue, evidence and a check after the change.

How does formal exam production divide these responsibilities?

Draft

“Make it better.”

Revise

Which question?  Which defect?  What counts as fixed?

# Slide 32

Exam committees repeat distinct tasks

Formal exam committees often separate drafting, illustration,
independent solving and review.

Drafting: a question stem and proposed key

Illustration: a geometry diagram

Independent solving: a worked answer without the proposed key

Review: an investigated defect or disagreement

# Slide 33

Turn committee tasks into software roles

Use the observed tasks to divide responsibilities. Down arrows map tasks to roles.

33

33

Separate the jobs, then choose the information each job needs.

What must Composer know to construct an item?

Write questions +
mark scheme

Composer

Attempt as
a candidate

Blind Solver

Revise and
check

Reviewer

Approve the
final paper

Human approver

Composer → visual request → Illustrator

Code checks structure. People decide approval.

# Slide 34

Composer: construct the requested item

The author needs a task, supporting knowledge and a clear output contract.

34

34

Private construction knowledge must not replace a printed condition.

What does Illustrator need from that item?

Plan + requirements

→

Fix topic, objective and demand.

Selected sources

→

Support content and calibrate style.

Output contract

→

Separate student text from private keys.

Composer MAY know the intended answer.

Output: item + proposed key/solution + visual request.

# Slide 35

Illustrator: draw the supplied facts

The drawing task needs explicit facts, not the author’s private answer.

35

35

Supply the visual facts; then check the drawing against the item.

Should the independent Solver receive the author’s key?

Question ID

Bind the visual to its item.

Local stem

Align labels with the task.

Coordinates / data

Supply geometry and units.

Constructed visual

A (0,0)

B (3,0)

C (0,2)

Private key WITHHELD · output: native drawing + binding/code checks

# Slide 36

Blind Solver: solve the student task

Constructed packet: keep what the student receives; remove the author’s proposed answer.

36

36

Hide the key; preserve the information needed to solve.

What if the author keeps a necessary condition private?

stem: “2 + 3?”

→

Defines the problem to solve.

choices: A5 / B6 / C7 / D8

→

Keeps the printed alternatives.

Drawings + passages

→

Preserves required student givens.

Writer field answer: A → WITHHELD, together with the private solution.

Fresh solving rules → answer + reasoning + solved / ambiguous / unsolvable.

# Slide 37

A hidden condition can leave two valid options

Constructed example: x > 0 is intended privately, but omitted from the printed item.

37

37

Investigate the visible task; a mismatch alone does not prove Writer fault.

Which attempt actually needs repair?

PRIVATE AUTHORING

Intended: x > 0
Proposed key: A

WITHHELD from Solver

PRINTED ITEM

Which value satisfies x² = 9?

A: 3     B: −3     C: 0     D: 1

3² = (−3)² = 9 → two valid options

First check every instruction the student receives.

# Slide 38

Reviewer: diagnose before repairing

Compare both attempts and the requirements before choosing the owner of a defect.

38

38

Attribute the defect; preserve uncertainty when the evidence is insufficient.

In what order must these jobs run?

Item + Writer solution

→

Check the problem and proposed key.

Independent reasoning

→

Recalculate; identify Solver mistakes.

Requirements + visuals

→

Check scope and source consistency.

Reviewer sees the Writer key. Blind Solver does not.

Output: located issue + evidence + Writer / Solver / unknown target.

# Slide 39

Define dependencies before scheduling

Conceptual sequential reference: process each intact section or shared-stimulus group.

39

39

Required content precedes solving; all units precede whole-paper Review.

Must another unit wait while the current one is being drawn or solved?

Repeat for each intact unit

Draft

Required visuals

Blind solve

After all units return

Merge

Review once

Repair if flagged

Human review

# Slide 40

Borrow the CPU idea: overlap independent units

Illustrative slots, not seconds: overlap units while preserving their own order.

40

40

Keep Draft → Visuals → Solve, then wait for all units before Review.

Next: what does the measured whole-paper timing comparison show?

Fully serial reference — conceptual

A

Draft

Visuals

Solve

B

Draft

Visuals

Solve

C

Draft

Visuals

Solve

Overlap independent units

A

Draft

Visuals

Solve

B

Draft

Visuals

Solve

C

Draft

Visuals

Solve

# Slide 41

Judge usability before efficiency

Project priorities: quality first, then efficiency.

0

Usable file

Format + PDF: 3/3

1

Correct keys

Target ≥95%; zero regressions

2

Useful checks

Catch errors; few false alarms

3

Efficient runs

Compare time, tokens and cost

Selection criteria · accuracy and regression goals are targets, not guarantees.

# Slide 42

Separate checking improved the recorded result

Historical Haiku 5.5 · reported correct questions.

CHART: {'categories': ['One-shot', 'Separated roles'], 'series': [{'name': 'Reported result', 'values': [50.0, 58.0]}]}

3 × 22 calculus questions per arm · combined architecture changes, not a context-only test.

# Slide 43

Targeted repair reversed the reported decline

Haiku 5.5 · sequential runs · correct questions out of 66.

CHART: {'categories': ['Old loop (v1)', 'Targeted repair (v2)'], 'series': [{'name': 'Before', 'values': [58.0, 55.0]}, {'name': 'After', 'values': [52.0, 65.0]}]}

Historical and v2 contracts differ · zero observed regressions across the six v2 paper runs.

# Slide 44

Zero false alarms still left a silent error

Haiku 5.5 · v2 parallel + repair · 3 × 22 calculus questions.

65/66

correct

0

false alarms

1

missed error

0 FP does not mean 0 errors.

Reported outcome: 65 correct items; no correct item flagged; the one wrong item received no warning.

# Slide 45

Parallel reduced whole-paper waiting time

Time through PDF · Haiku 5.5 v2 · both final arms: 65/66 correct.

CHART: {'categories': ['Sequence', 'Parallel'], 'series': [{'name': 'Reported result', 'values': [223.8, 186.2]}]}

16.8%

less time

3 papers per arm · configuration comparison: Sequence already overlaps Solver · throughput unmeasured.

# Slide 46

These suites cannot rank the models fairly

Different work is measured; there is no matched Opus v2 arm.

Haiku 5.5

Full paper → PDF

65/66 · 186.2 s

Suite B · v2 parallel + repair

Opus 5.5 medium

Starts after Composer

53/66 fixed · 84.1 s

Suite A · frozen drafts · supplied only

Three papers / drafts per arm · retain the Haiku candidate; no model, effort or cash-cost winner is proved.

# Slide 47

Return the exam with the evidence needed to review it

After generation and checking, the workflow returns linked artifacts for an author’s decision.

L2

47

47

Return links questions, keys and findings; a generated package is not an approval.

Next: what becomes stale when the author changes one question?

INPUT

User + application data

PROCESS INPUT

Resolve a usable brief

CREATE EXAM

Plan, generate and check

RETURN

Review the current draft

WHAT RETURN MUST KEEP LINKED

STUDENT PAPER

Question IDs
Stems, figures
Response spaces

PRIVATE KEY

Same question IDs
Answers
Worked explanations

REVIEW FINDINGS

Agreement / mismatch
Source warnings
Checks tied to content

AUTHOR’S
DECISION

Keep and approve
or
edit the current version

# Slide 48

Changing a question retires its old verification

A teacher-approval example: the same question ID can refer to different content versions.

L3

48

48

Recheck changed content; approve and export the exact revision now being reviewed.

Next: every screen and the assistant must share that same revision and status.

Illustrative version change • Section I / Q5

r7 · Q5 · content H1

Saved Solver check: matched
Question + exam approval: current

Edit Q5

r8 · Q5 · content H2

Q5 check removed → needs recheck
Q5 approval + exam approval cleared

Recommended review path

Recheck

Review

Approve r8

Prepared ASTRA UI fixture • Q1: proposed B, independent result missing
Original pixels • no model calls • not the Q5 edit illustrated at left

# Slide 49

One workspace keeps every view on the same exam

The shared Exam Model carries identity and status while the wrapper spans the whole workflow.

L3

49

49

Workspace and assistant support every stage; they are not extra generation steps.

Next: chat can reuse those handlers, but it must first identify the intended action.

WORKSPACE A  /  ACTIVE REVISION r8

EDITOR / SETUP

Read or edit the same brief

REVIEW / PREVIEW

Inspect current content

SHARED EXAM MODEL

Exam + question identities
Question / key / figure links
Revision + checks + approval
Task + pending action state

CHAT / ASSISTANT

Uses supported handlers

EXPORT

Checks approval + revision

Change to Workspace B? Re-check context; a late A result must not silently edit B.

# Slide 50

Similar words recur in different commands

Users often express different goals with similar command wording.

“Show the answer to question 5.”

“Check the answer to question 5 again.”

“Explain how to change the answer to question 5.”

“Change the answer to question 5.”

“Do not change the answer to question 5.”

# Slide 51

Nearly identical words require different actions

When users change the verb or add “don’t”, they can change the requested action.

L4

51

51

Constrain the action space; resolve meaning before selecting a supported instruction.

Next: study confusing scenarios before adding another phrase-specific patch.

USER COMMAND

SEMANTIC INTENT

“Show the answer to Q5”

READ existing key

“Recheck the answer to Q5”

VERIFY Q5

“Explain how to edit Q5’s answer”

GUIDE the user

“Edit Q5’s answer to B”

WRITE value B

“Don’t edit Q5’s answer”

PRESERVE state

FINITE INSTRUCTION LIBRARY

Choose a supported action

Check state + revision
Apply confirmation policy
Reuse existing UI handlers
Observe a result or failure

Keep goal, question ID, value / prohibition and current revision; abstract away wording variations.

# Slide 52

Study scenarios before patching individual phrases

Similar words, changed targets and stale state turn one-off failures into a structured test space.

L4

52

52

Scenario coverage guides development; live language understanding needs its own test.

Next: place these decisions on the whole problem tree and close the CT improvement loop.

REACTIVE ALTERNATIVE

Try a phrase  →  fail  →  add a special case  →  repeat

CHOSEN DEVELOPMENT ORDER

Map user tasks

Construct
contrast cases

Find recurring
intent patterns

Improve the
representation

Replay; test
held-out cases

Up-front labeling is a cost. Development examples must not become the only evaluation set.

OFFLINE • CONTRACT / ROUTING

197 entries • expected intent frames supplied
0 model calls; not live language accuracy

BOUNDED LIVE PHASE • ACTUAL STATUS

8 calls: 7 valid frames, 1 timeout
4 successful workflows; 0 exam writes

Reported records, not rerun here • no live generation → approval → export demonstrated

# Slide 53

Group 1 · Trial and Success

ASTRA · CS252 Computational Thinking

Team member | Student ID
Nguyễn Đình Minh Huy | 25125083
Nguyễn Đăng Khang | 25125017
Nguyễn Phú Trọng | 25125067
Châu Tấn Phát | 25125061
Lê Trần Hoàng Long | 25125087
Trần Ngọc Tuấn Anh | 25125004
Lê Quỳnh Anh | 25125071

Thank you
