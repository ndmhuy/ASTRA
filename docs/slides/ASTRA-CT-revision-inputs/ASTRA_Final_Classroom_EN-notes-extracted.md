# ASTRA_Final_Classroom_EN — original embedded notes
Source: /Users/huynguyen/Downloads/ASTRA_Final_Classroom_EN.pptx

## Notes 1
ASTRA is a teacher-facing exam-authoring workspace. The demonstration uses a 22-question Vietnamese high-school mathematics paper.

Source: [CT] – Last stretch · Draft and Better draft · https://docs.google.com/document/d/16HkRMw61LzvQSFqKQ1rmwdwlZeYwcDyb1emCeKFKBeg/edit
1

## Notes 2
ASTRA supports Vietnamese standardized assessment structures. We show the THPT Mathematics path. Scope in the Draft includes THPT Math, Physics, Chemistry, Biology, History, Geography and English, and V-ACT.

Source: [CT] – Last stretch · Draft and Better draft · https://docs.google.com/document/d/16HkRMw61LzvQSFqKQ1rmwdwlZeYwcDyb1emCeKFKBeg/edit
2

## Notes 3
The capture shows the supplied teacher brief in the real ASTRA app. The subsequent screens use a prepared demo fixture with the same exam structure. No model call was made to create these captures.

Source: [CT] – Last stretch · Draft and Better draft · ASTRA local demo
3

## Notes 4
The prepared ASTRA demo fixture has 12 multiple-choice questions, four true/false questions, and six short-answer questions. Question 1 asks for the coordinates of a local minimum.

Source: [CT] – Last stretch · Draft and Better draft · ASTRA local demo fixture
4

## Notes 5
This item is marked as needing cross-check. The Composer proposes option B, and the workspace shows that no independent result is available for comparison. Point to the reasoning and the Edit, Recheck and Approve controls.

Source: [CT] – Last stretch · Draft and Better draft · ASTRA local demo fixture
5

## Notes 6
The prepared demo fixture remains unapproved. The screen shows the preview and the status of revision 1. A teacher approves the current revision before downloading approved output.

Source: [CT] – Last stretch · Draft and Better draft · ASTRA local demo fixture
6

## Notes 7
The course design links observed patterns to algorithmic decisions: deterministic validation, structural retrieval, and independent review. More detailed patterns and the original wording are in the team’s source Google Doc.

Source: [CT] – Last stretch · Draft and Better draft · https://docs.google.com/document/d/16HkRMw61LzvQSFqKQ1rmwdwlZeYwcDyb1emCeKFKBeg/edit
7

## Notes 8
The three slot rows illustrate the data contract and do not reproduce the specific questions in the archived demo. Teacher uploads are parsed and normalized into text and a matrix. IDs allow the system to retrieve, regenerate, and audit a specific slot. A question slot can also carry grouping, point value and visual requirements.

Source: [CT] – Last stretch · Draft and Better draft · https://docs.google.com/document/d/16HkRMw61LzvQSFqKQ1rmwdwlZeYwcDyb1emCeKFKBeg/edit
8

## Notes 9
The source describes five components. Four process an exam in sequence and the fifth, the workspace and Chat V3, orchestrates the shared state across them.

Source: [CT] – Last stretch · Draft and Better draft · https://docs.google.com/document/d/16HkRMw61LzvQSFqKQ1rmwdwlZeYwcDyb1emCeKFKBeg/edit
9

## Notes 10
The schedule overlaps eligible section work instead of waiting for every section to finish drafting. The diagram omits checkpoint persistence for readability. Composer, Illustrator, Blind Solver, and Reviewer have distinct responsibilities.

Source: Google Doc · MAS Intelligence and Draft · https://docs.google.com/document/d/16HkRMw61LzvQSFqKQ1rmwdwlZeYwcDyb1emCeKFKBeg/edit
10

## Notes 11
The v2 loop assigns a suspected error to the stage that can address it. Unflagged items stay locked. One targeted repair pass was used in the benchmark. Model agreement remains a signal and the teacher retains final approval.

Source: Google Doc · MAS Intelligence · https://docs.google.com/document/d/16HkRMw61LzvQSFqKQ1rmwdwlZeYwcDyb1emCeKFKBeg/edit
11

## Notes 12
The corpus is split along document boundaries. Flat hybrid search is useful for ranking but can miss specific curriculum aspects. Structured Topic Packs supply the distinct required components and preserve provenance. E-R3 shows the threshold trades off false positives and recall.

Source: ASTRA RAG Benchmark Summary · E-R1 through E-R4 · E-R1 to E-R3
12

## Notes 13
The Instruction Library limits what chat can ask the application to do. Local routing resolves recognized cases; a model can emit a structured action when local routing defers. Action and schema validation are separate from browser execution. Mutating actions require confirmation, and a manual state change can make a pending action stale.

Source: Google Doc · ChatBot Intelligence · https://docs.google.com/document/d/16HkRMw61LzvQSFqKQ1rmwdwlZeYwcDyb1emCeKFKBeg/edit
13

## Notes 14
The one-shot result is the historical 3-seed reference, not a matched strict-v2 baseline. The topic-first replay used 31 identical topic-only queries, gold targets, shared corpus, hybrid ranking, and collection filters. The earlier loop pooled Solver warnings; the v2 one-pass loop distinguishes likely writing faults from Solver faults.

Source: [CT] – Last stretch · Draft and Better draft · Iterations and Benchmarks · https://docs.google.com/document/d/16HkRMw61LzvQSFqKQ1rmwdwlZeYwcDyb1emCeKFKBeg/edit
14

## Notes 15
The parallel no-loop and targeted-loop results share the v2 benchmark setup. The two extra correct answers are the observed difference across 66 items. Mean time covers the complete run through PDF. The one-shot historical baseline and strict v2 gate comparison are in Notes for the backup matrix.

Source: ASTRA · Concise Benchmark Summary by Model · Haiku 5.5 v2.
15

## Notes 16
Curriculum precision and aspect coverage are measured on the E-R2 structured slot benchmark. The false acceptance rate is lower-is-better and based on the benchmark’s out-of-scope traps. E-R1 hybrid α=0.60 obtained 0.897 Recall@5 on 64 queries and 0.925 on the held-out subset of 32.

Source: ASTRA RAG Benchmark Summary · E-R1 through E-R4 · E-R1 and E-R2.
16

## Notes 17
The 120 planned cases include 79 passed, four failed, 13 blocked and 24 not run. The graded denominator is 83. The paired UI comparison reached the strict outcome in all 12 tasks on both paths. Chat reduced observed scripted interactions from 17 to 12 with 312 typed characters versus zero in the direct UI. This does not measure human completion time.

Source: ASTRA · Conversational Agent Benchmark · L2 and paired UI tasks; corroborated by ASTRA · Chatbot Agent Benchmark Summary.
17

## Notes 18
E-R4 reported six of nine strict failures at the upstream Solver P3 stage. The LLM judge is an automated signal and was not a human answer-key gold standard. The separate Chat fallback pilot scheduled six attempts, graded two real-inference frames as schema-valid and passed one browser replay.

Source: ASTRA RAG Benchmark Summary · E-R1 through E-R4 · E-R4 and ASTRA · Conversational Agent Benchmark.
18

## Notes 19
End the spoken presentation here. Use the four backup slides on MAS, blind solvers, RAG and Chat as needed. The original eight Google Docs tabs remain available at the linked source.

Source: Google Doc · Team members · https://docs.google.com/document/d/16HkRMw61LzvQSFqKQ1rmwdwlZeYwcDyb1emCeKFKBeg/edit
19

## Notes 20
The 93.3 s historical baseline belongs to the recorded three-seed comparator. In the stricter separate re-run only seed 101 completed, at 17/22 correct and 74.3 seconds. Prefer within-v2 comparisons when discussing the specific impact of scheduling or repair. No causal cross-model comparison is implied.

Source: ASTRA · Concise Benchmark Summary by Model
20

## Notes 21
The study scored 24 distinct items both with correct and with injected wrong keys. Both arms reused the first blind response. The second arm added one parallel blind call. Latency measures paired-stage wall time.

Source: ASTRA benchmark · One vs. two blind solvers
21

## Notes 22
Most evidence comes from Composer-stage pairs rather than strict end-to-end completions. Report identifies the v2 exact numeric answer contract as an upstream failure point. See the team’s RAG report for E-R1 to E-R3 comparisons and parameter sweeps.

Source: ASTRA RAG Benchmark Summary · E-R1 through E-R4 · E-R4
22

## Notes 23
The offline replay and live pilot answer different questions. The live denominator is two graded results from six scheduled attempts. A valid response frame can fail upon browser execution. No matched whole-task comparison across local-only, LLM-first and hybrid policies was run.

Source: ASTRA · Conversational Agent Benchmark and ASTRA · Chatbot Agent Benchmark Summary
23
