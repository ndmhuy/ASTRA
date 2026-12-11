# Group1.pptx
Source: /Users/huynguyen/Downloads/Group1.pptx

## Slide 1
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

## Slide 2
Formal Problem Definition
PROBLEM DEFINITION
Given the teacher’s request and relevant knowledge, find an exam package ready for teacher review.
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
Relevant curriculum and exam materials
from the application database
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

## Slide 3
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

## Slide 4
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

## Slide 5
Decomposing the Exam Generation Problem
01   DECOMPOSITION
The mapping becomes three connected responsibilities.
ASTRA  |  CT proposal
5
L2
Exam generation  E = Φ(T, K; θ)
Input and Data
Organize the teacher’s request
and select relevant materials.
Generation Rules
Use the blueprint to guide
item selection and assembly.
Quality Control
Check content, blueprint
compliance and usability.
Data and constraints
Draft exam package
Review findings guide revision
A simple baseline starts with an LLM drafting and revising the exam.

## Slide 6
Naive LLM Loop: The Baseline
04   ALGORITHMIC DESIGN
Repeated prompting gives ASTRA a starting point for comparison.
ASTRA  |  CT proposal
6
L2
BASELINE
Teacher
request
LLM generates
a draft
User feedback
or model self-check
Request
regeneration
Revised prompt and context
Where this loop can fail
Blueprint drift
Prompting alone can miss constraints
on counts, marks or difficulty.
Dependent self-check
The same model can repeat its own
errors. Independent checks are absent.
Limited traceability
Unlogged changes make it hard to
trace, reproduce or compare runs.
How do exam writers organize drafting and independent review?

## Slide 7
The exam committee becomes an agent system
●  02  PATTERN RECOGNITION
ASTRA  |  CT proposal
L3  ●●○○○
7
A real exam committee separates writing, blind solving, challenge and approval to reduce self-checking bias.
REAL COMMITTEE
SYSTEM ROLE
Writer
→
Composer
Blind solver
→
Solver
Challenger
→
Critics
Validator / approver
→
Code Validator + teacher
The same division of responsibilities becomes the agent structure.

## Slide 8
Agent responsibilities and the stopping rule
●  01  DECOMPOSITION
ASTRA  |  CT proposal
L3  ●●○○○
8
Stop splitting when each role has one clear job that can be understood and tested on its own.
ROLE
ONE JOB
Composer
Draft questions to the blueprint
Retriever
Fetch sources with locators
Solver
Solve without seeing the answer key
Critics
Check clarity, difficulty and syllabus fit
Validator
Check count, marks and structure by code
Open decision: whether Educator is a separate role or part of Critics.

## Slide 9
One contract for every agent
●  03  ABSTRACTION
ASTRA  |  CT proposal
L3  ●●○○○
9
The role changes. The contract stays the same.
Goal       Input       Output       Tools       Gate       Review flag
A shared message format lets the Orchestrator pass work between roles and locate failures.

## Slide 10
Teacher intent becomes a fixed blueprint
●  02  PATTERN RECOGNITION
ASTRA  |  CT proposal
L3  ●●○○○
10
Clarify the teacher’s request until grade, subject, timing and exam constraints agree.
1
Request
2
Map to curriculum
3
Ask about gaps
4
Fix blueprint
If details conflict or remain missing, ask again before composition.
Open: maximum clarification rounds and blueprint acceptance criteria.

## Slide 11
Focus on Composer and Retriever: the corpus
02   PATTERN RECOGNITION
Teachers rely on a personal profile
Draw on past exams, curriculum standards, and pedagogical patterns
Recurring question types: MCQ, True/False, Short-answer
Characteristic distractor patterns and cognitive levels
03   ABSTRACTION
Preprocess into an approved corpus
Feature extraction: question format, syllabus unit, difficulty
Curate into standardized Question & Topic Profiles (profile_pack.py)
Rule: Only vetted sources with approved licenses enter corpus (Rule 8)
04   ALGORITHMIC DESIGN
Selective context loading for agents
MatrixRetriever queries relevant syllabus passages on demand
Composer receives focused context: knowledge + exemplar structure
Output schemas strictly enforced before downstream validation
L4
11

## Slide 12
Metrics for retrieval and coverage
Metric & Category
Evaluation role in ASTRA
Target Benchmark
CT Reasoning & Tag
RAG: Hit@5 / Recall@5
Are needed curriculum units retrieved in top 5?
≥ 90% (Gold dev benchmark)
🟥 PROBLEM · 🧠P
RAG: MRR (Reciprocal Rank)
Is the best matching knowledge passage ranked #1?
≥ 0.80 (Deterministic rank)
🟥 PROBLEM · 🧠P
RAG: Passage Hit@5
Retrieval precision at question granularity (Câu N)
≥ 85% (Exam question split)
🟥 PROBLEM · 🧠P
Boundary: Content Coverage
Syllabus topics covered in approved corpus
100% (High school math)
🟥 PROBLEM · 🧠D
Boundary: Gap Accuracy
Correctly detecting out-of-scope / missing queries
≥ 95% (No hallucinated data)
🟥 PROBLEM · 🧠D
Reliability: Source Validity
Evidence IDs exist and citations match verbatim
100% verified provenance
🟥 PROBLEM · 🧠D
12

## Slide 13
The output problem: format, quality, cost, diversity
00   PROBLEM DEFINITION
1. Artifact Formats (Vehicles)
DOCX (teacher edit), PDF (print), LaTeX (math)
Key distinction: format is container, not quality
Decouples rendering from pedagogical correctness
01   DECOMPOSITION
2. Quality Standard & Gates
Blind Solver agrees with Composer key 100%
Deterministic check: count, marks, schema
Matches approved cognitive distribution matrix
01   DECOMPOSITION
3. Trade-off Triangle
Quality target: ≥ 95% pass rate on first pass
Cost target: ~2,000 VND / complete exam
Latency: < 60s, max 3 repair rounds
[EMERGENT SUBPROBLEM] Two exams for the same blueprint must not duplicate stems → raises Diversity subproblem → slide 14
L4
13

## Slide 14
Diversity subproblem: two approaches
APPROACH A: STOCHASTIC SAMPLING (🧠P)
Dump large question bank in context
LLM picks questions at random from an oversized prompt context
Massive token consumption and prompt window overflow risk
LLM repeats common training patterns; fails to guarantee difficulty parity
APPROACH B: PARAMETRIC FILLING (🧠Dn + 🧠D)
Preassigned template & parameter engine
Code pre-assigns question templates and randomizes math parameters
100% non-repeating, deterministic verification, zero token waste for variation
High upfront authoring effort per topic; phrasing feels mechanical without LLM polish
ASTRA HYBRID SOLUTION: Code controls structure & parameter bounds (Deductive) + LLM refines natural phrasing (Probabilistic).
Target metrics: Jaccard similarity < 0.20 · Embedding distance > 0.70 · 100% blueprint compliance.
L4
14

## Slide 15
The composing pipeline
◆  04  ALGORITHMIC DESIGN
ASTRA  |  CT proposal
L4  ●●●●○
15
Proposed system design
1  Plan
Clarify intent; validate blueprint
2  Compose
Retrieve and draft by section
3  Check
Code gate; Critics; blind Solver
4  Confirm
Teacher reviews flags; export
Repair loop
Failed checks return to Composer while rounds remain; otherwise flag for teacher review.
Benchmark protocol
A: one agent. B: four roles sequentially. C: four roles with three parallel Composer batches. No repair or retries.
The benchmark compares architectures; the proposed repair loop was not part of those runs.

## Slide 16
Rules and Orchestrator states
◆  04  ALGORITHMIC DESIGN
ASTRA  |  CT proposal
L4  ●●●●○
16
Declarative: what must hold
Imperative: what happens next
Blueprint
Complete and consistent
Exam
Count, marks and structure valid
Review
Solver agrees; Critics pass
1
Clarify until blueprint passes or ask teacher
2
Compose and check the exam
3
Repair flagged items within the round limit
4
Teacher reviews unresolved flags, then approves export
Benchmark settings: Gemini 3.7; temperature 0.2; 8192 tokens/call; 22-question THPT Math blueprint. RAG/cache and retries disabled.

## Slide 17
Benchmark results and tuning parameters
◆  04  ALGORITHMIC DESIGN
ASTRA  |  CT proposal
L4  ●●●●○
17
A: baseline     B: sequential     C: parallel Composer batches     |     3 runs each
Measured metric
A
B
C
Median successful time (s)
25.15
42.4
30.0
Average cost (USD/exam)
0.0022
0.0060
0.0060
Run Success Rate
66.7% (2/3)
100% (3/3)
100% (3/3)
Run times (s): A 24.8 / 26.1 failed / 25.5     B 41.6 / 43.2 / 42.4     C 29.4 / 30.6 / 30.0
C median runtime is 29.2% lower than B across these runs.
Parameters to test next
Parameter
Range to try
Metric
Roles / concurrency
[TEAM TO SET]
Correctness, cost, time
Retrieval / repair rounds
[TEAM TO SET]
Precision, pass rate, cost
Model / context / privacy
[TEAM TO SET]
Quality, diversity, exposure

## Slide 18
Transfer: exam writing becomes one part of a virtual assistant
18
L5
L1–L4: Exam writing engine (Slides 2–17)
Zoom out → L5: Virtual assistant (bigger picture)
Virtual assistant app for teachers  (Structural + functional boundary)
1. Exam writing
Multi-agent core
(Slides 2 to 17)
2. UI / UX
Slide 19 · Low-friction surface
3. Chatbot assistant
Slide 20 · Predefined flows
4. Extra features
Slide 21 · Working
environment
Why zoom out?
An exam engine alone cannot reach teachers without a product wrapper.
UI / UX  (Slide 19)
Bridges low tech comfort with live progress and clear task naming.
Assistant  (Slide 20)
Turns vague teacher prompts into a structured ExamRequest.
Environment  (Slide 21)
Supports post-generation review, version comparison, and safe edits.
Line of thought.  
Each new branch needs its own pattern, starting from the user.

## Slide 19
UI/UX for teachers: user patterns drive a low-friction interface
19
L5
02   PATTERN RECOGNITION  ·  Teacher persona
PROPOSED
03   ABSTRACTION  ·  UI rules (lazy-user model)
Low comfort with technology
Low tolerance for complicated steps or technical jargon (friction).
Simple & task-named UI  (proposed)
Name actions by the teacher's task, not internal technical terms.
Limited patience  (Probabilistic)
Teachers drop off during long, silent, or opaque multi-agent runs.
Animation & live progress updates
Steady visual feedback at every pipeline stage ("dopamine" pacing).
Older users or poor eyesight  (Grouping)
Shared demographic trait across senior school teachers.
Large text & high contrast  (proposed)
Accessible typography and clear visual hierarchy across all screens.
Ethical constraint  (Deontic, proposed · Report §15):  
A simple interface must 
not hide uncertainty
 — solver flags, unverified quotes, and repair limits remain visible to the teacher.
Line of thought.  
Users do not know how to state requests clearly, so they need a proactive assistant.

## Slide 20
The assistant guides vague requests along predefined flows
20
L5
02   PATTERN RECOGNITION
Observed user pattern
(Inductive)
Most main users do not know how to prompt effectively or specify a full exam upfront.
Target: ExamRequest
• Subject & grade
• Duration & question count
• Topic & difficulty matrix
Teacher speaks
vaguely
Chatbot
Assistant
1. Suggest next step  
(predefined flows · Spatial/Temporal)
2. Ask about gaps & Q&A  
(about the app and the exam)
3. Gather into ExamRequest  (Abductive)
Fills missing subject, grade, duration, and matrix
Run the pipeline  (Slide 15)
Plan → Compose → Check → Confirm
4. Show progress on the UI
Agentic onboarding: teacher sees every step
Line of thought.  
After the exam is made, the teacher does not stop — they review, edit, and reuse it.

## Slide 21
Extra features: teachers refer back to past exams and revise them
21
L5
02   PATTERN  ·  Template matching
Observed pattern (Inductive): 
teachers tend to refer back to work they have done, or fix things based on it.
Refer back,
then edit
Core teacher workflow
Review and revise mechanism
Version history and side-by-side comparison across exam drafts.
Basic operations  (Deductive)
Replicate an exam, change the numbers, or restructure sections and marks.
"Change the numbers"  (Deductive, proposed)
Rule-based transform checked by code, not by calling the LLM again.
Provenance & decisions  (Deontic, proposed)
Every operation keeps its provenance and records the decision.
Student modes  (Decomposition, proposed)
Practice and mock exams are an extension, not the core.
Line of thought.  
All four branches are in place; now we step back and redraw the whole problem tree.

## Slide 22
Graph of the whole problem: one function grows into five layers
22
L1→L5
PROBLEM DEFINITION
01   DECOMPOSITION
P0: A usable, correct exam in the right form
P1: Input and database
P2: Formula set θ
P3: Quality control
P4: Getting it to users
What does the database
contain?
Corpus, matrices,
curriculum map
Naive: LLM loop
(baseline)
Multi-agent system
[PROPOSED · D-nnn]
P2.1: Agents and
the shared frame
P2.2: Composer and
Retriever, corpus
P2.3: Pipeline and
parameters
Quality metrics,
RAG
Cost, quality,
time
P3.3: Exam diversity
Approach A:
large context
Approach B:
preassigned
UI / UX
Assistant
Extra features
Rectangles = problems.  Rounded nodes = decisions/solutions (solid outline = proposed D-nnn, dashed = open).  Dashed arrows = subproblems raised later.
Line of thought.  
One function at the start grows into a multi-layer system of dependencies before the close.

## Slide 23
Wrap-up: reasoning across all four pillars, and the continuous loop
23
L1→L5
01  Decomposition
02  Pattern recognition
03  Abstraction
04  Algorithmic design
Deductive
Stop criteria: check each agent
Template match: exam fits the frame
Schema: every question is valid
Gates checked by code
Inductive
Split by the roles of the real committee
Rules drawn from old exams
Core model from many exams
Choose the process from experiments
Abductive
Pin a failure on one layer
Why the naive loop fails
Find the key variable behind errors
Repair loop: guess the cause of the error
Probabilistic
Measure cost/quality
Topic trends over the years
Pick enough context, drop noise
Temperature, sampling, diversity
Deontic
Boundaries of agent responsibility
Subject constraints
Policy, licences
Round limits, teacher approval
Spatial / temporal
Pipeline order
Trend over time
States
Parallel and sequential, loopback
The continuous loop  (DOING)
Design
4 pillars
Do
implementation
Run
simulation on
a test set
Analyse
new patterns
design → do → measure → fix
Close.  
CT is the strategy of the design phase; real results come from doing and measuring. Across 5 layers, one function grew into one product by reusing all 4 pillars.
