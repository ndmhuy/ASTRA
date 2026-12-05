# ASTRA_Final_Classroom_EN.pptx
Source: /Users/huynguyen/Downloads/ASTRA_Final_Classroom_EN.pptx

## Slide 1
CSC10014  /  COMPUTATIONAL THINKING
ASTRA
From teacher brief
to reviewable exam
GROUP 1  ·  TRIAL AND SUCCESS
01
Specify
02
Generate
03
Verify
04
Approve

## Slide 2
PROBLEM DEFINITION
What makes an exam ready to use?
Teachers need a valid exam, a reliable answer key, and control over what gets published.
ASTRA  /  TRIAL AND SUCCESS
02
GIVEN
GENERATE AND CHECK
DELIVER
Teacher brief
Subject, topic, difficulty, exam matrix and approved references.
→
Exam contract
Check structure and answers. Surface unresolved items for review.
→
Exam package
Student paper and teacher key with explanations, ready for approval.
Demo case
THPT Mathematics  ·  22 questions  ·  90 minutes

## Slide 3
PRODUCT DEMO · 1 / 4
Give ASTRA the exam brief
ASTRA  /  TRIAL AND SUCCESS
ASTRA workspace · captured interface
03
“Draft a 22-question high-school maths exam. Allow 90 minutes and use medium difficulty.”

## Slide 4
PRODUCT DEMO · 2 / 4
Inspect the draft paper
ASTRA  /  TRIAL AND SUCCESS
ASTRA workspace · captured interface
04
The paper follows the THPT Mathematics format, with 22 questions to complete in 90 minutes.
SECTION BREAKDOWN
12
Multiple choice
4
True/false
6
Short answer

## Slide 5
PRODUCT DEMO · 3 / 4
Review the proposed answer
ASTRA  /  TRIAL AND SUCCESS
ASTRA workspace · captured interface
05
ASTRA displays the reasoning and lets the teacher edit, recheck, or approve the item.
QUESTION 1
Needs a
recheck
Proposed answer: B
No independent result yet

## Slide 6
PRODUCT DEMO · 4 / 4
Preview the PDF before export
ASTRA  /  TRIAL AND SUCCESS
ASTRA workspace · captured interface
06
The PDF belongs to a specific revision. The teacher must approve that revision before export.
PREVIEW STATUS
Draft · Awaiting approval
Revision 1  ·  3 pages
Student paper and teacher key are separate outputs.

## Slide 7
COMPUTATIONAL THINKING · PATTERN RECOGNITION
Three exam patterns shaped the design
Each recurring problem becomes a concrete processing rule.
ASTRA  /  TRIAL AND SUCCESS
07
OBSERVED PATTERN
DESIGN RULE
Exam structure repeats
Question counts, response formats, and scoring follow reusable rules.
→
Encode a template and check counts and scores in code.
References have boundaries
A passage, worked example, or exam question may span several lines.
→
Index complete sections and retrieve evidence per question slot.
A polished draft can contain mistakes
A plausible response or answer key may still be incorrect.
→
Solve each draft independently and route disagreements to review.

## Slide 8
COMPUTATIONAL THINKING · ABSTRACTION
Model the exam as a matrix of question slots
A teacher’s prompt and source material become typed inputs that every stage can check.
ASTRA  /  TRIAL AND SUCCESS
08
EXAM-LEVEL CONSTRAINTS
THPT Mathematics
22 slots
3 sections
90 minutes
Scoring rules
→
Slot
Format
Topic
Difficulty
P1 · Q04
Multiple choice
Derivatives
Medium
P2 · Q02
True/false
Integrals
Medium
P3 · Q01
Short answer
Optimization
Medium
Each generated item adds its answer, explanation, source references, and review state.

## Slide 9
COMPUTATIONAL THINKING · DECOMPOSITION
Four stages share one exam state
Each stage passes a named artifact to the next stage.
ASTRA  /  TRIAL AND SUCCESS
09
Intake
Normalize teacher inputs.
Exam matrix
→
Retrieval
Find approved evidence by slot.
Source excerpts
→
Generation & QA
Draft, solve and check each item.
Reviewed draft
→
Teacher review
Approve and export a revision.
Paper and key
Workspace and Chat V3 route requests and track the same exam revision.

## Slide 10
ALGORITHM DESIGN · MAS
Draft in parallel, then solve independently
The Blind Solver receives student-facing questions. The Composer’s key stays with the Reviewer.
ASTRA  /  TRIAL AND SUCCESS
10
COMPOSE + VALIDATE
SOLVE BLIND
COMPARE ANSWERS
P1 · Multiple choice
Student-facing draft
→
Independent answer
→
Reviewer decision
→
P2 · True/false
Student-facing draft
→
Independent answer
→
Reviewer decision
→
P3 · Short answer
Student-facing draft
→
Independent answer
→
Reviewer decision
→
Assemble
the draft
Each Solver starts as its section’s draft becomes available. The Illustrator adds assets as needed.

## Slide 11
ALGORITHM DESIGN · MAS
A disagreement triggers a targeted repair
The Reviewer routes the item by where the suspected error originated.
ASTRA  /  TRIAL AND SUCCESS
11
REVIEWER DECISION
Compare the draft key with the blind answer
→
Agree and pass checks
Keep the item.
→
Suspected Solver fault
Rerun the Blind Solver for the affected item.
→
Suspected writing fault
Repair the item and verify it again.
The tested configuration allows one repair pass. Unresolved items go to the teacher.

## Slide 12
ALGORITHM DESIGN · RETRIEVAL
Give each question the evidence it needs
Topic-first search finds candidates. Topic Packs organize evidence for generation.
ASTRA  /  TRIAL AND SUCCESS
12
Question slot
Topic, scope and required aspects.
→
Rank candidates
Hybrid keyword and semantic retrieval.
→
Build a Topic Pack
Gather and check the required evidence.
→
Pass to Composer
Attach excerpts and source IDs.
If evidence is missing or outside the requested scope, surface the gap.

## Slide 13
ALGORITHM DESIGN · WORKSPACE
Map teacher requests to supported actions
Chat V3 uses the exam’s current state and a finite library of application actions.
ASTRA  /  TRIAL AND SUCCESS
13
Teacher request
Vietnamese command and current workspace state.
→
Local router
Handle a known intent or request a model fallback.
LLM fallback
Return a structured action.
→
Validate action
Check workspace state and confirm write actions.
→
Execute
Call the existing handler and report the result.
A manual edit can invalidate a pending action. The workspace then requires a fresh decision.

## Slide 14
DESIGN ITERATIONS
Three design choices changed after testing
The early versions exposed distinct problems in generation, retrieval, and verification.
ASTRA  /  TRIAL AND SUCCESS
14
EARLY APPROACH
WHAT WE CHANGED
WHY
Generate the entire paper in one call
→
Draft and verify by section
The historical one-shot run produced 50 correct answers out of 66.
Require subject and grade labels for search
→
Search by topic first
Relevant hits rose from 1/31 to 31/31 on matched topic-only queries.
Repeat the Solver and pool its warnings
→
Repair by suspected cause
The old loop could amplify false alarms. The new loop routes each item to the relevant worker.

## Slide 15
EVALUATION · MAS
Targeted repair corrected two more questions
Haiku 5.5 v2 · Three 22-question THPT Mathematics papers per configuration.
ASTRA  /  TRIAL AND SUCCESS
Source  ·  ASTRA benchmark summary by model
15
ANSWER-KEY ACCURACY
63/66 → 65/66
Correct answers across three papers
0
Previously correct answers became incorrect
Repair increased mean time from 148.4 s to 186.2 s. Both configurations passed format and PDF checks on all three papers.

## Slide 16
EVALUATION · RETRIEVAL
Topic Packs covered more of the curriculum
E-R2 · 40 THPT Mathematics matrix slots · Flat hybrid retrieval compared with structured Topic Packs.
ASTRA  /  TRIAL AND SUCCESS
Source  ·  RAG Benchmark Summary, E-R2
16
Flat hybrid
Structured Topic Packs
Curriculum precision
45.7%
90.3%
Required aspect coverage
25%
100%
False acceptance of out-of-scope queries ↓
100%
12.5%
The system still accepted some out-of-scope queries. Keep scope checks visible to teachers.

## Slide 17
EVALUATION · CHAT
Chat completed 79 of 120 planned cases
Pinned Chat V3 · Controlled browser panel with fixtures and no paid chat calls.
ASTRA  /  TRIAL AND SUCCESS
Source  ·  ASTRA Conversational Agent Benchmark
17
79
4
13
24
Passed
Failed
Blocked
Not run
95.2%
79 of 83 graded cases passed
17 → 12
User actions across 12 matched tasks, with 12/12 success on each path

## Slide 18
EVALUATION · BOUNDARIES
What still needs to be tested?
These gaps point to the next tests for academic reliability and classroom use.
ASTRA  /  TRIAL AND SUCCESS
18
Academic quality
Some defects survive repair. Solver agreement can miss errors shared by both agents.
Test independently labeled, representative THPT papers.
End-to-end reliability
Only 3 of 12 live RAG runs reached the strict end-to-end finish.
Fix the short-answer contract, then rerun matched pairs.
Teacher interaction
The Chat comparison used controlled browser tasks.
Measure real teachers completing typical tasks.

## Slide 19
CONCLUSION  /  Q&A
The teacher stays in control.
ASTRA turns a brief into a structured draft, checks it independently, and gives the teacher the evidence to approve it.
GROUP 1  ·  TRIAL AND SUCCESS
Nguyễn Đình Minh Huy
25125083
Nguyễn Đăng Khang
25125017
Nguyễn Phú Trọng
25125067
Châu Tấn Phát
25125061
Lê Trần Hoàng Long
25125087
Trần Ngọc Tuấn Anh
25125004
Lê Quỳnh Anh
25125071
COMPUTATIONAL THINKING
19

## Slide 20
Q&A · GENERATION
How much time does each MAS configuration take?
Haiku 5.5 v2 · Mean seconds from generation through PDF. Correctness out of 66 items.
ASTRA  /  TRIAL AND SUCCESS
Source  ·  ASTRA benchmark summary by model
20
Configuration
Correct
Mean time (s)
Mean tokens
Historical one-shot
50/66
93.3
9,792
Sequential, no repair
55/66
182.6
≥126,372
Parallel, no repair
63/66
148.4
139,002
Sequential + targeted repair
65/66
223.8
≥144,887
Parallel + targeted repair
65/66
186.2
161,344
Parallel repair was 16.8% faster than sequential repair at the same observed accuracy.
The historical one-shot baseline passed 3/3 under its original checks and 1/3 under the strict v2 schema.

## Slide 21
Q&A · INDEPENDENT VERIFICATION
Why use one Blind Solver by default?
Paired pilot · Six complete text-only fixture pairs out of ten attempts.
ASTRA  /  TRIAL AND SUCCESS
Source  ·  One vs. two blind solvers
21
Metric
One solver
Two solvers
Injected wrong keys flagged
24/24
24/24
Correct keys falsely flagged
0/24
0/24
Provider calls
6
12
Reported tokens
7,371
14,793
Mean solver-stage time
10.27 s
14.62 s
The second solver detected zero additional injected errors in this pilot.
The fixture pilot used literal key comparisons. Generated exams and diagram-dependent questions need separate evaluation.

## Slide 22
Q&A · RETRIEVAL
What does retrieval change in live runs?
E-R4 live ablation · 12 runs planned across paired retrieval-off and retrieval-on conditions.
ASTRA  /  TRIAL AND SUCCESS
Source  ·  RAG Benchmark Summary, E-R4
22
Outcome
RAG off
RAG on
Composer provenance coverage
0%
100%
Mean P1 Solver agreement
11.67/12
12.00/12
Difficulty alignment, automated judge
80.68%
84.85%
Mean Composer tokens
58,390.5
79,680.8
Agreement in the only complete E2E pair
17/22
20/22
Only 3 of 12 runs reached strict end-to-end completion. Six of nine failures involved Solver P3.
The automated judge and Solver agreement are evaluation signals. Human review is needed to establish academic correctness.

## Slide 23
Q&A · CHAT
How did Chat perform in replay and live tests?
Historical matched replay and a separate live Haiku 5.5 fallback pilot.
ASTRA  /  TRIAL AND SUCCESS
Source  ·  ASTRA Agent and Chatbot benchmark summaries
23
Experiment
Measurement
Result
Historical replay
V3 local route coverage
19/40
Historical replay
Correct among locally routed
19/19
Live fallback pilot
Scheduled attempts graded
2/6
Live fallback pilot
Schema-valid frames among graded
2/2
Live fallback pilot
Successful browser replays among graded
1/2
Live fallback pilot
Median request latency
6.76 s
Two graded live frames are too few to estimate production reliability.
