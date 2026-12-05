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

The Teacher's Exam-Writing Problem

PROBLEM DEFINITION

Before defining fields or algorithms, we explain what the teacher needs ASTRA to do.

ASTRA  |  CT proposal

A.I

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

# Slide 4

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

# Slide 5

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
Cosmetic layout details

The same mapping can serve different requests by varying the inputs and blueprint constraints.

# Slide 6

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

# Slide 7

Decomposing the Exam Workflow

01   DECOMPOSITION

Reading files does not decide what to test, and a plan is not a verified exam. We separate these jobs, with a shared exam model and support for the teacher throughout.

ASTRA  |  CT proposal

5

L2

5. Product Wrapper

Workspace, assistant, progress, saved work and teacher decisions

TEACHER INPUT

PROCESS INPUT

CREATE EXAM

RETURN PACKAGE

Teacher interaction

Capture the request
and supplied files

2. Input
Processing

Recover requirements,
source content and gaps

3. Plan + Retrieve

Decide question coverage
and select evidence

4. Generate + Verify

Draft questions, keys
and explanations; check

Teacher review

Inspect, revise,
approve and export

The Wrapper supports teachers before, during and after generation; revision returns work to the affected core.

1. Exam Modeling — shared contract

Requirements, question/group IDs, sources, key links and review/version state

One workflow, five responsibilities—not five sequential runtime steps.

# Slide 8

Input Processing: From Files to Evidence

01   DECOMPOSITION

We zoom into Process input: recover what the teacher wants, what each file contributes, and what remains unread or uncertain.

ASTRA  |  CT proposal

I-00

L2

Teacher input

2. Process input

Create exam

Return package

1. Shared ExamModel   |   5. Product Wrapper supports the whole workflow   |   YOU ARE HERE: Input Processing

TEACHER INPUT

Request
Exam matrix
Sample paper
Knowledge references

2. INPUT PROCESSING

Interpret the roles
Recover content and structure
Keep coverage and findings

TO EXAM PLANNING

Structured requirements
Source-aware content
Read coverage and findings

This is a logical handoff inside the adopted input/planning black box, not a claim of separate app calls.

Planning needs usable information and its limits—not merely the text returned by a file reader.

# Slide 9

Why We Reject One LLM for Every Raw File

INPUT PROCESSING

The obvious shortcut sends the request and every file to one LLM. The documents have different jobs, and their reading cost is uneven.

ASTRA  |  CT proposal

I-01

L2

Prompt + all raw files

One LLM

One mixed interpretation

Large files add context and cost; scans, noise and lost structure make omissions harder to diagnose.

Decision: We do not use “send every raw file to one LLM” as the final input strategy.

TABLE
Teacher provides | Its job | Risk when roles are mixed
Exam matrix | Counts, topics, difficulty and scoring requirements | Rows can lose which requirement belongs to which question.
Sample paper | Examples of wording and question form | Its topics or answers may be mistaken for binding requirements.
Reference material | Subject knowledge and supporting context | Irrelevant, incorrect or out-of-scope content can distract the model.

# Slide 10

Recognizing Input Roles and Reading Complexity

02   PATTERN RECOGNITION

Those failures suggest two classifications: what the document is for, and how its content can be recovered. The same PDF type can serve different roles.

ASTRA  |  CT proposal

I-02

L2

Pattern: Teacher-supplied documents often differ in both the job they serve and the effort needed to recover their content.

Document role and reading difficulty are separate decisions; extension alone cannot determine the route.

TABLE
Document role | Directly recoverable text/structure | Scan, complex layout or visual content
Matrix: requirements | CSV rows retain question addresses and constraints. | A scanned grid may need layout reading; a blurred cell stays unknown.
Sample: form and style | Text questions illustrate wording and item types. | Diagrams and shared passages need their relationships preserved.
Reference: knowledge | Searchable passages retain source/page locators. | Scanned formulas or figures may need OCR or visual interpretation.

# Slide 11

How Input-Core Failures Changed the Design

DESIGN ITERATIONS

Tests of the adopted input/planning core exposed different failures. Each prompted a targeted change rather than simply a larger prompt.

ASTRA  |  CT proposal

I-03

L2

Historical development records of the input/planning subsystem adopted intact by ASTRA. Commit details are in the notes.

More text, more replies or more indexed pages do not by themselves establish a faithful input plan.

TABLE
Development evidence | What it revealed | Resulting design decision
Matrix replay: 40 addressed units retained | A summary count cannot preserve every question’s demand. | Retain row addresses, outcomes and count conflicts.
10 image replies; 4 partial; scope resolver timed out | A returned reply is not necessarily a complete read. | Track per-asset coverage; use bounded reading and recovery.
199 pages indexed; requested scope still unresolved | An index does not establish the meaning or scope of the task. | Bound admission and select the required source scope.
Intake gaps could be flags while planning continued | Candidate planning and source-read completeness are different properties. | Carry findings; check required plan fields separately.

# Slide 12

Routing Each File to a Suitable Reading Path

04   ALGORITHMIC DESIGN

We derive a route from the two axes: preserve readable structure, use bounded interpretation where needed, and carry source identity and findings forward.

ASTRA  |  CT proposal

I-04

L2

Inventory +
role hints

Identity, purpose,
size/page limits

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

Evidence packet for planning

Role, addressed requirements, source/page IDs, recovered content, reading coverage and unresolved findings

Planning may build a candidate from this packet; unknown source values and any later estimates stay distinct.

Plan readiness and source-read completeness are different checks; findings remain attached.

# Slide 13

What the Routed Reader Should Return

WORKED EXAMPLE

Apply the route to the Chemistry example: the matrix constrains the paper, the sample illustrates form, and the reference supplies knowledge.

ASTRA  |  CT proposal

I-05

L2

Illustrative request: “Create a medium-difficulty Chemistry exam on organic chemistry. Follow the matrix and use the sample for style.”

CONCEPTUAL SOURCE AND CANDIDATE VALUES — NOT A CAPTURED APP RESPONSE

SOURCE: UNKNOWN

Q08 difficulty cannot be read from the matrix.

PLAN: PROVISIONAL ESTIMATE

Medium from the overall request; not from the matrix.

A proposed plan value is not a recovered source value. Keep both the origin and the unresolved finding.

TABLE
Input | Recovered information | Role in the candidate plan
Scanned matrix | 12 example items; Q08 difficulty cannot be read. | Addressed requirements with an unread-cell finding.
Sample-paper PDF | Multiple-choice wording and a shared-question layout. | Examples of form and style; not new binding counts.
Reference chapter | Relevant organic-chemistry passages with page IDs. | Knowledge evidence with source locators.

# Slide 14

Evaluating the Input Processor

EVALUATION

The route makes testable predictions. Compare it with the one-model shortcut on the same files, checking faithful information before time and cost.

ASTRA  |  CT proposal

I-06

L2

Use held-out files, include failures, and report results separately for document role and reading condition.

A cheaper route wins only after it preserves requirements, source meaning and visible gaps.

TABLE
Check | What to measure | What would count as a failure
Role fidelity | Requirements, sample features and subject facts stay in their correct roles. | A sample answer or topic becomes an unrequested requirement.
Reading fidelity | Human-checked fields recovered by text/table/scan/visual condition; omissions reported. | A missed or blurred value is reported as read and certain.
Candidate and status fidelity | Source unknowns, plan estimates, findings and outer missing-field checks stay distinct. | A ready-shaped plan is treated as proof of complete source reading.
Efficiency after fidelity | Model calls, tokens, elapsed time and cost on matched inputs. | An apparent saving is achieved by silently dropping required information.
