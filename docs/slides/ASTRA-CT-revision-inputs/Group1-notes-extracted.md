# Group1 — original embedded notes
Source: /Users/huynguyen/Downloads/Group1.pptx

## Notes 1
Walk through the five levels as a qualitative roadmap for the wider proposal. The early slides define an exam package, identify reusable structure, and examine a baseline. Later levels revisit the pillars to organize review roles, design the system, and support the teacher workflow. The glyphs show selected contributions at each level. Start by asking what a usable exam package requires.
Sources: English and Vietnamese ASTRA slide plans, original slide 1 and the L1–L5 complexity scale. Design follows Thinking in Four Pillars.

## Notes 2
Ask for enough information to establish the exam’s purpose, subject scope, and required structure. Samples and references are examples of supporting material when supplied. The plans do not settle mandatory form fields, database coverage, or corpus size. The three quality conditions are acceptance criteria. To see how a generator might meet them, look first for recurring structures in comparable exams.
Sources: English and Vietnamese ASTRA slide plans, original slides 2–4 and the critical review of slides 2–4. Design follows Thinking in Four Pillars.

## Notes 3
The two papers are illustrative. The plans describe format and question types as plausible recurring features, but provide no sampled papers or measured frequency. Shared fields can be encoded once, with values such as topic coverage and difficulty set for each request. This motivates a common model for a class of exam requests.
Sources: English and Vietnamese ASTRA slide plans, original slide 5, Pattern Recognition, and its critical review. Design follows Thinking in Four Pillars.

## Notes 4
The structure described on the previous slide motivates the configurable rule set. For example, section order can be a rule while item counts and coverage change with the exam. The abstraction omits paper-specific details from the general model. Required presentation constraints still belong in the blueprint. Next, separate the responsibilities needed to produce and verify the output.
Sources: English and Vietnamese ASTRA slide plans, original slide 5, Abstraction, and its critical review. Design follows Thinking in Four Pillars.

## Notes 5
The three branches specify what needs to be solved. Input and Data supplies the information and constraints. Generation Rules determines how the exam is assembled. Quality Control reviews the draft against the acceptance criteria and returns findings to guide revisions. The diagram leaves implementation choices open. The next slide examines a simple attempt at drafting and revision.
Sources: English and Vietnamese ASTRA slide plans, original slide 5, Decomposition, and its critical review. Design follows Thinking in Four Pillars.

## Notes 6
The baseline is repeated prompting with informal feedback or a self-check by the same model. Users may add context between rounds. The listed mechanisms are risks of this simple setup. Their frequency and impact remain unmeasured, and a structured LLM workflow could address them. Use the same acceptance criteria from slide 2 when comparing alternatives. This motivates looking at how people organize exam drafting, solving, and review.
Sources: English and Vietnamese ASTRA slide plans, original slide 6 and the critical review of slide 6. Design follows Thinking in Four Pillars.

## Notes 7


## Notes 8


## Notes 9


## Notes 10


## Notes 11
Slide 11 Notes: Focus on Composer and Retriever. Teachers use their mental profile (Pattern); we abstract this into an approved, vetted corpus (Abstraction); then selectively supply context via MatrixRetriever (Algorithmic Design).
11

## Notes 12
Slide 12 Notes: Metrics for retrieval and coverage. Demonstrates concrete benchmark targets from eval.py: Hit@5, MRR, Passage Hit, Gap Accuracy, and Source Validity.
12

## Notes 13
Slide 13 Notes: The output problem decomposes into delivery containers (DOCX/PDF), quality gates (Blind Solver agreement), and trade-off economics, revealing the emergent Diversity Subproblem.
13

## Notes 14
Slide 14 Notes: Diversity subproblem. Stochastic sampling (A) vs Parametric template filling (B). ASTRA adopts a Hybrid architecture combining deterministic skeleton with LLM rephrasing.
14

## Notes 15


## Notes 16


## Notes 17


## Notes 18
Slide 18 · Transfer: from exam writing to a virtual assistant (DECOMP Functional + Structural, Level L5).
Zooming out to the bigger picture: Exam writing (slides 2 to 17) becomes one core subproblem inside the virtual assistant app alongside UI/UX, Chatbot assistant, and Extra features.
Next: each new branch needs its own pattern, starting from the user -> Slide 19.

## Notes 19
Slide 19 · UI/UX for teachers (PATTERN -> ABSTRACT, Level L5).
Causal mapping from teacher persona traits (Probabilistic + Grouping) to UI requirements (lazy-user model): task-based naming, animation & progress updates, large text/high contrast, and the Deontic ethical constraint from Report section 15 (a simple interface must not hide uncertainty).
Next: users do not know how to state requests -> a proactive assistant -> Slide 20.

## Notes 20
Slide 20 · The assistant (PATTERN -> ALGO, Level L5).
Left: pattern (most main users do not know how to prompt effectively, Inductive) and target ExamRequest schema.
Right: assistant behaviour along predefined flows: Suggest next step (Spatial/Temporal), Ask about gaps & Q&A, Gather basic inputs (subject, grade, duration, matrix) into ExamRequest (Abductive), Run the pipeline (Slide 15), and Show progress on the UI (agentic onboarding).
Next: after the exam is made the teacher does not stop -> Slide 21.

## Notes 21
Slide 21 · Extra features and working environment (PATTERN -> ALGO, Level L5).
Center: 'refer back, then edit' circle. Around it: review/revise mechanism (version history, comparison), basic operations (replicate, change numbers, restructure), code-checked 'change the numbers' (Deductive), provenance logging (Deontic), and student modes as a non-core extension (Report section 15, Decomposition).
Next: redraw the whole problem tree -> Slide 22.

## Notes 22
Slide 22 · Graph of the whole problem process (DECOMP + PROBLEM, Level L1 -> L5).
Read top-down: each layer is one split; dashed arrows are unsolved subproblems raised along the way.
Status tags follow Slide 18 of the template: nothing is DECIDED until recorded in DECISIONS.md (D-nnn); Multi-agent system and Naive baseline are PROPOSED; Approach A vs B for exam diversity are OPEN.

## Notes 23
Slide 23 · Wrap-up: reasoning x pillar matrix, and the loop (All 4 pillars, Level L1 -> L5).
Left: mapping matrix from Slide02 with ASTRA examples (mirrors Slide 14 of Destination.pptx).
Right: Slide01 continuous loop (Design: 4 pillars -> Do: implementation -> Run: simulation on a test set -> Analyse: new patterns).
Return to Slide 1: thinking went from one function to one product through 5 layers, reusing all 4 pillars at every layer.
