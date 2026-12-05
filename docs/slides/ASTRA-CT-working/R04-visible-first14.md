# Slide 1

Map of the Line of Thought

ASTRA is a proposal to help teachers create exams. The four pillars recur as the problem grows.

ASTRA  |  CT proposal

1

Rising complexity

Progression of the talk

L1

Define one task

Specify a usable
exam package.

L2

Model the task

Reuse a blueprint,
split the work and
assess a baseline.

L3

Organize roles

Use the exam
committee as a
design analogy.

L4

Design the system

Coordinate context,
checks and repair.

L5

Support teachers

Extend the design
to the teacher’s
workflow.

Problem Definition

Decomposition

Pattern Recognition

Abstraction

Algorithmic Design

# Slide 2

Human Language Problem Definition

PROBLEM DEFINITION

ASTRA  |  CT proposal

L1

Teachers need exams that match their topic, difficulty and format, but writing and checking them takes time.
They provide a request and, when useful, an exam matrix or reference files.
ASTRA uses these inputs and its approved knowledge to draft the paper, answers and explanations.
The teacher reviews the checks and unresolved items, then decides what to approve.

REQUEST

“Create a 22-question THPT Mathematics exam: 90 minutes, medium difficulty.”

RECEIVE

A student paper
A teacher key with worked solutions
Review findings for the teacher

Next: define what ASTRA is given, what it produces, and what the result must satisfy.

# Slide 3

Human Language Problem Definition


PROBLEM DEFINITION

L1

# Slide 4

Formal Problem Definition

PROBLEM DEFINITION

Given teacher inputs, application knowledge and exam constraints, produce a package for teacher review.

ASTRA  |  CT proposal

2

L1

GIVEN · INPUT

PROCESS

FIND · OUTPUT

Teacher request

Exam purpose, subject and scope
Blueprint and format requirements
Sample exams or references, if supplied

Application knowledge

Approved corpus and preprocessed
passages, profiles and templates

Generate the
exam package

Exam package

Exam paper

Answer key and worked solutions

Flags for teacher review

ACCEPTANCE CRITERIA

Content correctness

Accurate, grounded answers
and solutions.

Format and blueprint compliance

Matches item counts, marks,
difficulty mix and duration.

Teacher usability

Review and export without
rebuilding the paper.

# Slide 5

Recognizing Patterns in Exam Creation

02   PATTERN RECOGNITION

Comparable exams can share a structure even when their questions change.

ASTRA  |  CT proposal

3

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

# Slide 6

From Patterns to Abstraction

03   ABSTRACTION

The blueprint turns recurring features into configurable rules for a class of exam requests.

ASTRA  |  CT proposal

4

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

# Slide 7

From Exam Abstraction to a Workflow

04   ALGORITHMIC DESIGN

The abstraction defines what an exam package contains. We now arrange the work needed to turn teacher inputs and application knowledge into that package.

ASTRA  |  CT proposal

W1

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

# Slide 8

Decomposing the Exam Workflow

01   DECOMPOSITION

Capturing a request, interpreting its files and creating an exam are distinct jobs. Shared exam records and teacher support keep their results connected.

ASTRA  |  CT proposal

5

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

# Slide 9

Input Processing: From Files to Evidence

01   DECOMPOSITION

We zoom into Process input: recover what the teacher wants, what each file contributes, and what remains unread or uncertain.

ASTRA  |  CT proposal

I-00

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

# Slide 10

The Shortcut: One LLM Reads Every File

INPUT PROCESSING

A well-instructed model may keep roles separate. The shortcut still asks one call to recover layouts, interpret content and resolve exam constraints together.

ASTRA  |  CT proposal

I-01

L2

Prompt + all raw files

One AI model (LLM)

One model-based interpretation

Routing sets limits on pages, attempts and reading cost. Whether it improves results needs the matched-file test.

Decision: We do not use one LLM for every raw file; comparative benefits still need measurement.

TABLE
Teacher provides | Its job | Risk when roles are mixed
Exam matrix | Counts, topics, difficulty and scoring requirements | Rows can lose which requirement belongs to which question.
Sample paper | Examples of wording and question form | Its topics or answers may be mistaken for binding requirements.
Reference material | Subject knowledge and supporting context | Irrelevant, incorrect or out-of-scope content can distract the model.

# Slide 11

Recognizing Input Roles and Reading Complexity

02   PATTERN RECOGNITION

We classify both purpose and recoverability. Start from the teacher’s stated use; one file can contain a matrix, questions and reference content.

ASTRA  |  CT proposal

I-02

L2

Pattern: Across matrices, samples and references, we repeatedly encounter direct text/table recovery or content needing layout/visual interpretation. Preserve the document’s role in either case.

Document role and reading difficulty are separate decisions; extension alone cannot determine the route.

TABLE
Document role | Directly recoverable text/structure | Scan, complex layout or visual content
Matrix: requirements | CSV rows retain question addresses and constraints. | A scanned grid may need layout reading; a blurred cell stays unknown.
Sample: form and style | Text questions illustrate wording and item types. | Diagrams and shared passages need their relationships preserved.
Reference: knowledge | Searchable passages retain source/page locators. | Scanned formulas/figures may need text recognition (OCR) or visual interpretation.

# Slide 12

What Input-Core Development Taught Us

DESIGN ITERATIONS

Development observations motivate the safeguards: preserve individual requirements, report incomplete reads, identify requested content and separate plan status from reading coverage.

ASTRA  |  CT proposal

I-03

L2

Development observations from the input/planning core used by ASTRA. Sources and scope are in the notes.

More text, more replies or more indexed pages do not by themselves establish a faithful input plan.

TABLE
Development observation | What it shows | Design response
Matrix replay retained 40 question/statement requirements | A check must inspect individual requirements, not only the total. | Preserve addresses, requirements and conflicts.
Ten image replies included four partial reads; the requested-content step timed out | Receiving a reply does not prove complete reading or scope understanding. | Track coverage, limit recovery attempts and retain unresolved findings.
All 199 pages were indexed, but the requested content remained unresolved | A page index alone does not identify the content the teacher requested. | Identify the requested content before using it as plan evidence.
A draft plan could be formed while input gaps stayed flagged | A proposed plan can exist while its source evidence is incomplete. | Report plan completeness and reading gaps separately.

# Slide 13

Routing Each File to a Suitable Reading Path

04   ALGORITHMIC DESIGN

We derive a route from the two axes: preserve readable structure, use bounded interpretation where needed, and carry source identity and findings forward.

ASTRA  |  CT proposal

I-04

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

# Slide 14

What the Routed Reader Should Return

WORKED EXAMPLE

Consider a new, illustrative Chemistry request. Each file’s reading condition changes the action and the information passed to planning.

ASTRA  |  CT proposal

I-05

L2

Illustrative request: “Create a medium-difficulty Chemistry exam on organic chemistry. Follow the matrix and use the sample for style.”

CONCEPTUAL SOURCE AND CANDIDATE VALUES — NOT A CAPTURED APP RESPONSE

SOURCE: UNKNOWN

Q08 difficulty cannot be read from the matrix.

PLAN: COMPLIANCE UNRESOLVED

An overall “medium” request does not determine Q08’s level.

Report “Q08 matrix compliance unresolved,” even if every draft-plan field has a value.

TABLE
Input condition | Reading action | What planning receives
Scanned matrix; Q08 difficulty remains illegible | Read the grid and preserve cell links; leave the illegible value unknown. | Twelve question rows, recovered requirements and a specific Q08 finding.
Sample PDF with text and a shared-question layout | Recover wording and preserve which questions share the material. | Examples of form/style, without adding binding counts or topics.
Relevant Chemistry passages are recoverable | Read the selected passages and retain their page references. | Supporting subject material traceable to its source.

# Slide 15

Evaluating the Input Processor

EVALUATION

This is the evaluation plan. Compare both routes on the same new files; measure information preservation before claiming a time or cost benefit.

ASTRA  |  CT proposal

I-06

L2

Use files not used to design the route, include failures, and separate results by purpose and reading condition.

A cheaper route wins only after it preserves requirements, source meaning and visible gaps.

TABLE
Check | What to measure | What would count as a failure
Role fidelity | Requirements, sample features and subject facts stay in their correct roles. | A sample answer or topic becomes an unrequested requirement.
Reading fidelity | Human-checked fields by reading condition. Q08: correctly reporting “unread” preserves the gap. | A guessed Q08 level is labelled as recovered from the blurred matrix cell.
Honest plan and reading status | Keep unread source values, plan suggestions, findings and checks for required plan fields distinct. | A filled-in draft plan is treated as proof of complete reading or matrix compliance.
Efficiency after fidelity | Model calls, tokens, elapsed time and cost on matched inputs. | An apparent saving is achieved by silently dropping required information.
