# Verbatim user inputs from this presentation task

Internal source record. Read with SOURCE-OF-TRUTH.md; latest user corrections supersede earlier directions. Not presentation copy.

## User input 1

<image name=[Image #1] path="/Users/huynguyen/Downloads/IMG_6D3141A53BB1-3.jpeg">
</image>
<image name=[Image #2] path="/Users/huynguyen/Downloads/IMG_6D3141A53BB1-2.jpeg">
</image>
<image name=[Image #3] path="/Users/huynguyen/Downloads/IMG_6D3141A53BB1-1.jpeg">
</image>
/Users/huynguyen/Downloads/Group1.pptx /Users/huynguyen/Documents/ASTRA/tmp/astra-workflow-delivery-2026-11-30-reviewed [Image #1] [Image #2] [Image #3] ASTRA · 4-Agent Pipeline Evolution (Haiku 4.5 · Haiku 5.5 · Opus 5.5)
Part 0 · Ranked Evaluation Criteria (Hard Gate First, Then Quality & Efficiency)
 
To evaluate models and architectures fairly, ASTRA ranks criteria across 4 priority tiers—failing Tier 0 disqualifies a configuration immediately, before considering speed or cost:
 
Tier
Rank
Evaluation Criterion
Role & Threshold
Practical Impact for Teachers
Tier 0 · Hard Gate (Pass / Fail)
#1
Required Format & PDF Export
Mandatory 100% (3/3) — Wrong format, missing questions, wrong point totals, or failed PDF → DISQUALIFIED.
An exam with missing items, duplicate options, or broken PDF is unusable no matter how fast or cheap it is.
Tier 1 · Academic Quality (Highest Priority)
#2
Answer Key Accuracy (Accuracy)
Target ≥ 95% (higher is better).
Wrong math answers pose the greatest academic risk to teachers and students.
 
#3
Zero Regressions (0 Regression)
Mandatory = 0 broken correct items when enabling a repair loop.
An automated fix loop only adds value if it improves the exam without breaking already-correct items.
Tier 2 · Verification Reliability (Review Experience)
#4
Error Detection (Wrong Flagged)
As close to 100% as possible (eliminating Baseline's 0% silent errors).
Any remaining mistake must be surfaced clearly so teachers can address it before publishing.
 
#5
Minimal False Alarms (False Positives)
As close to 0 as possible.
Excessive false alarms (18–19 items) waste teacher review time and erode trust.
Tier 3 · Performance & Cost (Tie-breaker / Selection)
#6
Wait Time & Reliability (Latency)
Faster is preferred; 0 timeouts.
Ensures a smooth, dependable exam authoring workflow.
 
#7
Operating Cost (Tokens / Cost)
Lower cost is preferred (aligned with ASTRA's low-cost target).
Determines real-world scalability (why Haiku 5.5 is chosen over Opus 5.5).

 
 
 
 
Part 1 · Baseline (Single AI Generating the Entire Exam in 1 Shot)
 
Model
Format + PDF
Correct / 66
Accuracy
Wrong
Wrong Flagged
False Alarms (FP)
Mean Time / Exam
Mean Tokens / Exam
Haiku 4.5 
100% (3/3)
48/66
72.7%
18
— (no Solver)
—
81.3 ± 18.1s
13,466 ± 3,422
Haiku 5.5 
100% (3/3)
50/66
75.8%
16
— (no Solver)
—
93.3 ± 17.9s
9,792 ± 228
Opus 5.5 medium 
33.3% (1/3)
18/22 (n=1)
81.8%
4 (n=1)
— (no Solver)
—
83.7 ± 7.4s
30,497 ± 6,947

 
 
*Opus 5.5 Baseline passed only 1/3 format checks (rep-2 failed P2 objective IDs; rep-3 placed choices on True/False items); its single passing exam scored 18/22 (81.8%) with 4 wrong questions (P1-10, P2-3c, P3-1, P3-5).
 
Problem Revealed:
●  	Fast (~81–93s/exam), but accuracy sits at only 72.7% – 81.8%—far below the 95% target—and lets 4–18 wrong questions slip out with 0% warnings.
●  	Even switching to a stronger, costlier model (Opus 5.5 medium) fails 2/3 format checks in 1-shot mode, and on its single passing exam, Opus contradicts its own written solution in 3 of the 4 wrong questions (P1-10, P2-3c, P3-1) with zero alerts.
Part 2 · Baseline vs. Sequence (Loop = 0 — 4-Agent Pipeline Running Sequentially)
 
Model
Configuration
Format + PDF
Correct / 66
Accuracy
Wrong
Wrong Flagged
False Alarms (FP)
Mean Time / Exam
Mean Tokens / Exam
Haiku 4.5 
Baseline
100% (3/3)
48/66
72.7%
18
0%
—
81.3 ± 18.1s
13,466 ± 3,422
Haiku 4.5 
Sequence (L0)
100% (3/3)
53/66
80.3% (+7.6%)
13
11/13 (84.6%)
2
183.5 ± 14.8s
66,099 ± 1,183
Haiku 5.5 
Baseline
100% (3/3)
50/66
75.8%
16
0%
—
93.3 ± 17.9s
9,792 ± 228
Haiku 5.5 
Sequence (L0)
100% (3/3)
58/66
87.9% (+12.1%)
8
7/8 (87.5%)
9
193.1 ± 16.1s
70,540 ± 1,770
Opus 5.5 med 
Baseline
33.3% (1/3)
18/22 (n=1)
81.8%
4 (n=1)
0%
—
83.7 ± 7.4s
30,497 ± 6,947
Opus 5.5 med 
Sequence (L0)
100% (3/3)
53/66 
80.3% 
13
12/13 (92.3%)
4
137.9 ± 30.7s
68,455 ± 16,116

 
 
What Improved & What Bottleneck Emerged:
●  	Moving to a 4-agent sequential pipeline (Sequence, Loop = 0) brings every model—including Opus 5.5 from 1/3—to 100% (3/3) Format + PDF.
●  	Accuracy jumps immediately by +7.6% to +12.1% and error detection leaps from 0% → 84.6% – 92.3%.
●  	New bottleneck: Running sections one after another more than doubles wait time (~183–193s end-to-end) and accuracy still sits at ~80%–88% without a repair pass.
Part 3 · Why Use Two Agents (Composer + Blind Solver) Instead of a Single Composer?
 
Dimension
Single Composer (Writes Questions & Answer Key Together)
Two Agents: Composer + Blind Solver (Independent Blind Solve)
Confirmation Bias
The same generation pass writes both the question and the key, so arithmetic slips propagate silently into confident-sounding wrong solutions.
Strict Isolation: Blind Solver receives ONLY the student exam paper (with all Composer answers and solutions hidden), forcing an independent solve from scratch.
Error Detection
0% — all 16–18 wrong questions in Baseline escape unflagged (and Opus 5.5 Baseline fails 2/3 format checks + gets 4/22 wrong on its passing exam).
84.6% – 92.3% of wrong questions are caught on the very first pass (Sequence L0) across Haiku 4.5, Haiku 5.5, and Opus 5.5.
Foundation for Repair
Provides no external verification signal to identify which items need fixing.
Produces two-way independent evidence enabling Reviewer to distinguish Writer errors from Solver errors later on.

 
 
 
 
Part 4 · Sequence (Loop = 0) vs. Parallel (Loop = 0)
 
To solve the 2× latency bottleneck from Part 2, we run the 3 exam sections (P1 / P2 / P3) concurrently and start each section's Solver as soon as its Composer finishes:
 
Model
Configuration (Loop = 0)
Format + PDF
Correct / 66
Accuracy
Wrong
Wrong Flagged
False Alarms (FP)
Mean Time / Exam
Mean Tokens / Exam
Haiku 4.5 
Sequence (L0)
100% (3/3)
53/66
80.3%
13
11/13 (84.6%)
2
183.5 ± 14.8s
66,099 ± 1,183
Haiku 4.5 
Parallel (L0)
100% (3/3)
52/66
78.8%
14
13/14 (92.9%)
9
100.5 ± 19.8s (-45.2%)
67,084 ± 6,073
Haiku 5.5 
Sequence (L0)
100% (3/3)
58/66
87.9%
8
7/8 (87.5%)
9
193.1 ± 16.1s
70,540 ± 1,770
Haiku 5.5 
Parallel (L0)
100% (3/3)
54/66
81.8%
12
11/12 (91.7%)
5
114.4 ± 24.0s (-40.8%)
69,444 ± 2,233
Opus 5.5 med (Suite A · post-Composer)
Sequence (L0)
100% (3/3)
53/66 (fixed)
80.3% (fixed)
13
12/13 (92.3%)
4
137.9 ± 30.7s
68,455 ± 16,116
Opus 5.5 med (Suite A · post-Composer)
Parallel (L0)
100% (3/3)
53/66 (fixed)
80.3% (fixed)
13
12/13 (92.3%)
8
84.1 ± 30.8s (-39.0%)
69,946 ± 5,862

 
 
Result:
●  	Parallel execution cuts wait time by 39.0% – 45.2% across all 3 models while maintaining 100% Format + PDF and 91.7% – 92.9% error detection.
●  	Remaining gap: Errors are now detected fast, but accuracy is still ~79%–88% because we have not yet added a loop to fix them.
 
 
 
Part 5 · First Repair Attempt: Sequence + Loop = 1 & Parallel + Loop = 1 (Version 1 — v1)
 
Next, we tried adding a first-generation loop (Loop = 1, v1)—running an extra verification/rewrite pass without distinguishing whether the Writer or Solver caused the mismatch:
 
Model
Configuration (v1)
Format + PDF
Correct / 66
Accuracy
Loop Impact
Wrong
Wrong Flagged
False Alarms (FP)
Mean Time / Exam
Mean Tokens / Exam
Haiku 4.5 
Sequence (L0) → Seq + L1
3/3 → 3/3
53 → 41/66
80.3% → 62.1%
-12 items
25
25/25 (100%)
2 → 18
183.5s → 233.7s
66.1k → 72.9k
Haiku 4.5 
Parallel (L0) → Par + L1
3/3 → 3/3
52 → 48/66
78.8% → 72.7%
-4 items
18
16/18 (88.9%)
9 → 8
100.5s → 176.2s
67.1k → 71.7k
Haiku 5.5 
Sequence (L0) → Seq + L1
3/3 → 3/3
58 → 52/66
87.9% → 78.8%
-6 items
14
12/14 (85.7%)
9 → 19
193.1s → 237.9s
70.5k → 71.5k
Haiku 5.5 
Parallel (L0) → Par + L1
3/3 → 3/3
54 → 46/66
81.8% → 69.7%
-8 items
20
17/20 (85.0%)
5 → 18
114.4s → 149.8s
69.4k → 75.2k
Opus 5.5 med 
Sequence (L0) → Seq + L1
3/3 → 2/3*
39/44 (2 drafts)
88.6%* (fixed)
Alert-only (D2 timeout)
5*
5/5 (100%)*
4 → 5*
137.9s → 168.0s
68.5k → 70.0k
Opus 5.5 med 
Parallel (L0) → Par + L1
3/3 → 3/3
53/66 (fixed)
80.3% (fixed)
Alert-only
13
12/13 (92.3%)
8 → 10
84.1s → 129.6s
69.9k → 80.8k

 
 
*Opus 5.5 Seq + L1 completed 2/3 drafts (D1 & D3 = 44 questions, 5 original errors) because D2 timed out at 240.0s.
 
Why Loop v1 Failed:
●  	Regressed on 4/4 end-to-end setups (-4 to -12 questions) and caused false alarms to surge to 18–19—failing Criterion #3 (0 Regression) and #5 (Minimal FP) while adding +35s to +76s/exam.
●  	Even on Opus 5.5 (alert-only), Loop v1 pushed FPs up to 10, consumed 80.8k tokens (excluding Composer), and timed out at 240s on Seq + L1.
●  	Root cause: Without attributing whether the Writer or Solver made the mistake, the loop overwrote or flagged already-correct items.
 
 
 
Part 6 · Redesigning the Architecture: Sequence + Loop = 1 & Parallel + Loop = 1 (Version 2 — v2 Targeted Loop)
 
To fix the exact failure mode uncovered in Part 5, we redesigned the pipeline into v2 with strict exact-fraction calculation verification and a Targeted Loop (max 1 pass):
1. Solver fault → re-run Solver only on the student paper (keep Writer's question & key untouched).
2. Clear Writer fault → repair only the flagged question, then run an independent Solver re-check.
3. Unflagged items → strictly locked (guaranteeing 0 regressions).
 
Model & Configuration (v2 · Suite B)
Format + PDF
Correct / 66
Accuracy
Loop Impact
Wrong
Wrong Flagged
False Alarms (FP)
Mean Time / Exam
Mean Tokens / Exam
Haiku 5.5 · Sequence (Loop = 0)
100% (3/3)
55/66
83.3%
—
11
10/11 (90.9%)
4
182.6 ± 11.9s
≥ 126,372
Haiku 5.5 · Sequence + Loop = 1 (v2)
100% (3/3)
65/66
98.5%
+10 fixed (0 regressions)
1
0/1
2 (-2)
223.8 ± 38.7s
≥ 144,887
Haiku 5.5 · Parallel (Loop = 0)
100% (3/3)
63/66
95.5%
—
3
2/3 (66.7%)
1
148.4 ± 26.8s (-18.7%)
139,002 ± 12,973
Haiku 5.5 · Parallel + Loop = 1 (v2)
100% (3/3)
65/66
98.5%
+2 fixed (0 regressions)
1
0/1
0 (-1)
186.2 ± 28.1s (-16.8%)
161,344 ± 14,327

 
 
(Note: When v2's strict exact-fraction calculation check was applied to single-shot Haiku 5.5 Baseline with retries = 0, it passed only 1/3 seeds [seed 101: 17/22], confirming that strict mathematical verification requires the multi-agent pipeline.)
 
Final Conclusion (and Why Haiku 5.5 Wins Over Opus 5.5)
1. Complete turnaround from v1 → v2: Instead of regressing by -6 to -8 questions with 18–19 false alarms, Targeted Loop v2 repairs +12 wrong questions (+10 Seq, +2 Par) with 0 regressions, reaching 98.5% (65/66)—exceeding the 95% goal—and 0 false alarms (FP = 0).
2. Winning configuration across all 4 tiers: Haiku 5.5 · Parallel + Loop = 1 (v2) passes Tier 0 (100% Format + PDF), wins Tier 1 (98.5% accuracy, 0 regressions), wins Tier 2 (0 FP), and wins Tier 3 (186.2s — 16.8% faster than Sequence + Loop, 0 timeouts).
3. Why Opus 5.5 is unnecessary for v2: Across Parts 1–5, Opus 5.5 (medium) showed no advantage over Haiku 5.5 (1/3 Baseline format, 12/13 vs. 13/13 error detection, ~33–52% more tokens, ~11–39% slower, timeout on Seq + L1), while Haiku 5.5 v2 already achieves 98.5%, 0 FP at far lower cost and higher reliability.


 Chúng tôi đang làm slides thuyết trình sản phẩm cuôis cùng cho môn Computational Thinking. 1. Loop v1 (Bản cũ — "Sửa mù, không phân rõ ai sai")
Cách làm: Thấy có câu lệch đáp án nhưng không phân biệt lỗi do Người soạn (đề sai) hay do Người giải (tính nhầm), hệ thống đẩy đi viết lại/chạy lại hàng loạt (hoặc ở chế độ chỉ cảnh báo thì gom tất cả bất đồng lại thành một danh sách cờ dài).
Chuyện gì xảy ra?
Nhiều khi câu đề vốn đã đúng, chỉ tại Người giải tính nhầm — nhưng v1 vẫn bắt sửa lại đề → "chữa lợn lành thành lợn què", làm hỏng luôn những câu đang đúng.
Vì sửa lan man và gộp cờ mù, số câu đúng bị báo nhầm tăng vọt.
Hậu quả thực đo:
Độ đúng tụt mạnh -4 đến -12 câu (VD: Haiku 5.5 Parallel tụt từ 81,8% → 69,7%).
Cảnh báo nhầm (FP) vọt lên 18–19 câu / 66 câu.

2. Loop v2 (Bản mới — "Targeted Loop: Đúng người, đúng câu, khóa câu đúng")
Cách làm: Trước khi sửa, Tổ trưởng (Reviewer) kiểm tra rõ từng câu bị lệch và áp đúng 3 nguyên tắc cứng (chạy tối đa 1 vòng):
Niêm phong câu đã đúng: Mọi câu không bị đánh dấu đều bị khóa nguyên vẹn — không ai được đụng vào → đảm bảo 0 câu bị sửa hỏng.
Lỗi do Người giải (Solver tính nhầm): Giữ nguyên 100% câu hỏi và đáp án của Người soạn; chỉ bắt Người giải tự tính lại đúng câu đó (vẫn giấu đáp án).
Lỗi rõ ràng do Đề/Đáp án (Writer sai): Chỉ sửa đúng 1 câu bị lỗi đó, rồi đưa qua cho Người giải kiểm tra độc lập lại để xác nhận.
Kết quả thực đo (Haiku 5.5):
Sửa thành công +12 câu sai (Sequence: 55 → 65/66, Parallel: 63 → 65/66).
0 câu đúng bị làm hỏng (0 Regression).
Cảnh báo nhầm giảm về 0 (Parallel: 1 → 0), chốt độ đúng 98,5% (65/66).

 Trên đây tôi có đinhs kèm proposal slide kèm feedback. Nhìn chung tôi đúc kết được những quy luật sau nên được đóng gói thành bộ skills. 1. Nội dung các phân tích dựa vào 4 pillars of Computational Thinking: Decomposition, Pattern Recognition, Abstraction, Algorithmic Design./Users/huynguyen/Downloads/Slide01-IntroCompThinking\ \(1\).pdf /Users/huynguyen/Downloads/Slide02-FundamentalOfThinkingReasoning\ \(1\).pdf /Users/huynguyen/Downloads/Slide03-Mastering_Decomposition\ \(1\).pdf /Users/huynguyen/Downloads/Slide04-Mastering_Pattern_Recognition\ \(2\).pdf /Users/huynguyen/Downloads/Slide05-Mastering_Abstraction\ \(1\).pdf /Users/huynguyen/Downloads/2026_Project_Virtual_Assistant_Academic-03\ \(1\).pdf 


Category
Item
Description / Details
Inputs
Teacher prompts
Topic, curriculum scope, general difficulty, and custom generation rules.
Exam matrices (optional)
Question count, duration, section breakdown, scoring, and per-question topic & difficulty.
Reference materials (optional)
Curricula (curated/uploaded), sample exams, and supplemental files in PDF, DOCX, CSV, TXT, MD, or JSON.
Outputs
Reviewed student papers
Teacher-approved exams containing question stems, visual assets, and response spaces.
Reviewed teacher answer-keys
Teacher-approved exams containing every question, visual assets, correct answers, and step-by-step explanations.
Export formats
PDF, DOCX, LaTeX, Markdown, JSON.

** Thiếu input của app cả trên cả dưới

Category
Field / Element
Type / Specification Details
Input files
Teacher prompts
string
Exam matrices
.pdf, .docx, .md, .txt, .csv, .json
Reference materials
.pdf, .docx, .md, .txt, .csv, .json
Output files
Student papers
.pdf, .docx, .tex, .md
Teacher answer-keys
.json
Data Spec: Questions
Question format / group type
enum
Question group
pair<enum, array<question>>
Metadata (ID, Section, Topic)
Question ID: int | Section: int | Topic: string
Difficulty & Scoring
Difficulty: enum | Scoring: float
Visual elements
object<TikZ: string, asset: string, caption: string> | null
Options
multiple-choice / true-false: map<enum(a, b, c, d), string>
short-answer: null
Data Spec: Keys
Question ID
int
Correct answer
multiple-choice: enum(a, b, c, d)
true/false: map<enum(a, b, c, d), boolean>
short-answer: float | integer | string
Explanation
string
Blind Solver agreement
boolean
Source excerpts
array<string>
Teacher approval
boolean

    - Scope:
        - THPT (Math, Physics, Chemistry, Biology, History, Geography, English), V-ACT (120 questions across Vietnamese, English, Math, logic, data analysis, and scientific reasoning).
        - We chose THPT with these subjects and V-ACT primarily for its standardised format exam papers, which are highly demanded. 
        - Reasons for not choosing other subjects:
Literature: Not in multiple-choice format
Informatics, Technology, and Economics&Law Education: Lacks sufficient reference materials and sample exams compared to other subjects
 2. Slide cần phải tường minh, chia rõ ràng các mục, tiêu đề chính xác, từ ngữ chính xác, dễ hiểu, có những chỗ nên được abstract, ngay cả ngươì không technical cũng hiêủ được. 3. Cách viết một pattern: phải được biểu diễn dưới dạng các câu thuần tuý, cú pháp thông thường là S + frequency + V + O. 4. Nói kĩ hơn về tiêu đề và liên kết, mỗi slide khi nhìn vào phải giúp người đọc nhìn ra ngay slide này dùng làm gì, có câu chốt, không bắt đoán ý tiềm ẩn bằng quá nhiều hình minh hoạ/diagram, hoặc liệt kê mà không nói rõ nguyên nhân. 5. Thầy muốn chúng tôi tập trung nói về những decision trong quá trình phát triển sản phẩm và phân tích nó, đặc biệt là nhưngx cái có intelligence index cao. Về pattern sẽ tốt nếu nó là một góc nhìn thú vị, không quá trivial, và nên từ các vĩ nhân hoặc công ti lớn đã aps dụng thành công. Cái flow ban đầu tôi đang nghĩ là vẫn pattern -> abstraction -> decomposition of the problem -> Phân tích sâu hơn từng subproblems. Vẫn nên cả rải rác những pattern nhỏ. Và quan trọng là nên có minh chứng, con số, chứng minh vì sao chọn quyết định đó là đúng nhất trong số nhiều phương án. Okee về những cái mà chúng tôi cho rằng là thông minh nhất. a. Cơ chế xử lí input nhiều bước b. Cơ chế mutation c. LLM-augmented d. multiagent pipeline e. Chatbot. Tức ở bên trong những cái này có những cái decision, bạn giúp tôi tìm ra nó. Đối với a, b, c nó nằm trong lịch sử phát triển của Lecturing, bạn giúp tôi tìm và truy xuất lại những gì đã thử, để đến cuối cùng chọn cơ chế này. I. PROBLEM DEFINITION
1. Human language
    - Context: There is always a need to create exams. While AI already satisfies part of that demand, the quality of its outputs remain unflattering, hence the problem of “examslop”. Our project aims to “deslop” the exams, thereby enhancing automated exam generation for teachers.
- Context version 2:
Teachers need exams that are accurate, correctly structured, and appropriate in difficulty. However, manually writing and checking exams takes considerable time, while AI can produce incorrect questions or answers.
    - Problem statement: Our system allows teachers to type a request, and to provide exam matrices & reference materials; and our system will produce reviewed student papers and reviewed teacher answer-keys for the user.

Given a teacher’s requirements and approved reference materials, how can we automatically generate an exam package with answers and explanations, check it, and present it for teacher approval?
    - Sample input and output:
        - The user types “hóa thpt, chỉ có phần hóa hữu cơ”
        - Our system gives:

2. formal    



Category
Item
Description / Details
Inputs
Teacher prompts
Topic, curriculum scope, general difficulty, and custom generation rules.
Exam matrices (optional)
Question count, duration, section breakdown, scoring, and per-question topic & difficulty.
Reference materials (optional)
Curricula (curated/uploaded), sample exams, and supplemental files in PDF, DOCX, CSV, TXT, MD, or JSON.
Outputs
Reviewed student papers
Teacher-approved exams containing question stems, visual assets, and response spaces.
Reviewed teacher answer-keys
Teacher-approved exams containing every question, visual assets, correct answers, and step-by-step explanations.
Export formats
PDF, DOCX, LaTeX, Markdown, JSON.

** Thiếu input của app cả trên cả dưới

Category
Field / Element
Type / Specification Details
Input files
Teacher prompts
string
Exam matrices
.pdf, .docx, .md, .txt, .csv, .json
Reference materials
.pdf, .docx, .md, .txt, .csv, .json
Output files
Student papers
.pdf, .docx, .tex, .md
Teacher answer-keys
.json
Data Spec: Questions
Question format / group type
enum
Question group
pair<enum, array<question>>
Metadata (ID, Section, Topic)
Question ID: int | Section: int | Topic: string
Difficulty & Scoring
Difficulty: enum | Scoring: float
Visual elements
object<TikZ: string, asset: string, caption: string> | null
Options
multiple-choice / true-false: map<enum(a, b, c, d), string>
short-answer: null
Data Spec: Keys
Question ID
int
Correct answer
multiple-choice: enum(a, b, c, d)
true/false: map<enum(a, b, c, d), boolean>
short-answer: float | integer | string
Explanation
string
Blind Solver agreement
boolean
Source excerpts
array<string>
Teacher approval
boolean

    - Scope:
        - THPT (Math, Physics, Chemistry, Biology, History, Geography, English), V-ACT (120 questions across Vietnamese, English, Math, logic, data analysis, and scientific reasoning).
        - We chose THPT with these subjects and V-ACT primarily for its standardised format exam papers, which are highly demanded. 
        - Reasons for not choosing other subjects:
Literature: Not in multiple-choice format
Informatics, Technology, and Economics&Law Education: Lacks sufficient reference materials and sample exams compared to other subjects
II. COMPUTATIONAL THINKING
DECOMPOSITION of task into smaller components
We decompose our project into 5 main components:
INPUT INTAKE AND EXAM MODELING
KNOWLEDGE RETRIEVAL
GENERATION PIPELINE AND VERIFICATION
REVIEW AND EXPORT
WORKSPACE, AND CHAT ORCHESTRATION
ALGORITHMIC DESIGN of the core workflow
Having these five components, we propose a five-stage system workflow for solving it: 
    - Step 1: Convert raw teacher prompts, exam matrices, and reference materials into a unified exam matrix.
    - Step 2: Retrieve related grounded source excerpts from reference materials for each question in the exam matrix.
    - Step 3: Generate questions and visual assets while enforcing automated verification before teacher review.
    - Step 4: Surface automated verification signals in the teacher review interface for inline question editing, revision history tracking, teacher approval, and export into reviewed student papers and reviewed teacher answer-keys.
    - Step 5: Encapsulate exam state, and chat pane orchestration inside a single workspace.

INPUT INTAKE AND EXAM MODELING
What can the user input? How does that impact the generation of exams?
1. PATTERN RECOGNITION

What is the pattern?
Consequence of this pattern?
Solution?
Teachers reuse standard structures, matrices, or prompts; layouts, question counts, and duration repeat for THPT/V-ACT exams.
Exam structures follow predictable rules, but input methods vary by teacher preference.
Support template, detailed form, and chatbot-guided modes for setup.
Reference materials and matrices are uploaded in diverse file formats (PDF, DOCX, CSV, TXT, images) and edited frequently.
Unstructured files must be parsed seamlessly without data loss or generation disruption.
Implement intake with upload validation, OCR, file parsing, storage, and removal controls.
Questions use standard formats (MCQ, T/F, short-answer) and multi-question groupings (cloze, passage-based).
Questions can be abstracted into standardized schemas regardless of subject label.
Standardize question modeling to enable modular generation and automated verification.

2. ABSTRACTION
Because the problem accepts unstructured teacher prompt, exam matrix, and reference material inputs across diverse subject domain rules, the system must first convert raw teacher inputs into a unified structured specification [ABSTRACTION].
Downstream exam generation isn't largely impacted by the file type of the reference materials once OCR text extraction and the intake planner parse necessary information [ABSTRACTION]. Therefore, the intake planner should normalise all uploaded file formats into one unified exam matrix and text corpus before generation.
Once an exam matrix defines a question's topic, section, difficulty, format, grouping, and validation rules, generation no longer depends on surface-level subject labels. Instead, every question is modeled uniformly as a parameterized slot constrained by curriculum scope [ABSTRACTION]. This fact also lends way to parallelised exam generation since the questions are now independent of each other.

Stripped-out Information (Irrelevant / Noise)
Core Data Kept (Retained Computational Concept)
• Surface-level subject labels


• Parameterized question slots
• Raw file formatting and diverse file types
• Unified exam matrix


KNOWLEDGE RETRIEVAL FROM REFERENCE MATERIALS
Once the exam matrix defines what each question must test, the system must retrieve grounded source excerpt data from reference material so that generated questions remain inside the curriculum scope.
1. PATTERN RECOGNITION

What is the pattern?
Consequence of this pattern?
Solution?
In real-world curriculum documents and sample exams, passages and questions generally have explicit structural boundaries.
If we use fixed-size text chunking, we will break these explicit structural boundaries during corpus indexing and search.
We should implement context-aware passage splitting for materials retrieval.


GENERATION PIPELINE AND VERIFICATION
Having a structured exam matrix and grounded source excerpt data, the system must generate each question and visual while catching mathematical, logical, and structural defects through automated verification before the teacher reviews the draft exam.
- Role separation:
  - In real-world exam authoring, drafting questions, creating visuals, solving questions independently, and auditing errors often are distinct cognitive tasks [PATTERN RECOGNITION], so the generation pipeline should be split between Composer, Illustrator, Blind Solver, and Reviewer [DECOMPOSITION].
        - The Composers
- Validation rules, and fault-tolerant execution:
    - Exam execution can be section processing/batch processing, per-question regeneration, versioning (pause, resume, retry, stop, recovery, reuse).
  - Question generation and automated verification aren't largely impacted by passive telemetry collection (provider usage, execution timing, cost traces, and academic, reviewer, retrieval, and chat routing benchmarks) [ABSTRACTION]. So our workers can work independently, while still being able to interact with abstracted interfaces of each other.
- Step-by-step generation and automated verification algorithm:
  - Having all of exam matrices, source excerpts, Composer, Illustrator, Blind Solver, Reviewer, validation rules, and durable checkpoints, we propose a fault-tolerant generation pipeline that executes in eight steps [ALGORITHMIC DESIGN]:
            Step 1: Splitting the exam per the matrix and loading reference knowledge.
            Step 2: Parallelised exam sections drafting (Composer).
            Step 3: Checking structure and formatting rules automatically.
            Step 4: Creating diagrams, tables, and assembling the draft exam (Illustrator).
            Step 5: Solving the exam independently without seeing the key (Blind Solver).
            Step 6: Comparing answers and auditing for errors (Reviewer).
            Step 7: Repairing only flagged questions and rerouting to the right worker (Composer / Illustrator / Blind solver).
            Step 8: Packaging the final exam for teacher review and approval.
            Throughout all: Auto-saving (checkpointing) and tracking time and cost (telemetry).

Context:
- Composer: đặc tả đề thi (độ khó, nội dung,...), hướng dẫn ra đề, nội dung kiến thức
-> Mục tiêu: Đưa ra đề thi chuẩn format và chuẩn nội dung
- Solver: nội dung đề thi được composer sinh ra, hướng dẫn cách một đề thi nên được ra
-> Composer thường hay quá tải vì phải tuân theo quá nhiều hướng dẫn, nên có một xác suất (10%) một số câu đưa ra không có đáp án, có 2 đáp án hoặc đáp án quá đơn giản
-> Cần một có solver chuyên trách kiểm tra lại đáp án
- Crosscheck: có những câu quá khó mà giới hạn model không thể xử lí, crosscheck sẽ đứng ra quyết định giải lại hoặc đưa lên cho người dùng quyết

Composer: Ra một phần 30 câu, instruction: mỗi câu chỉ có một đáp án đúng duy nhất, không có cách hiểu khác, vượt quá khả năng hiểu biết AI: instruction, làm không đúng instruction
- Câu 20: có 2 đáp án
- Câu 10: không có đáp án

Solver: giải lại toàn bộ


- Nếu composer và solver ra cùng một đáp án -> xác suất cao là câu đó trong khả năng (98% là đúng)
- Nếu khác đáp án -> câu này cần kiểm duyệt lại
 + Thông thường nếu quá 2 lần kiểm duyệt mà vẫn chưa thống nhất được, quan sát câu đó thường yêu cầu logic cao -> có những câu mà mãi không thống nhất model -> vượt quá khả năng -> giao cho con người
- Còn một con kiểm tra lại: reviewer: nó sẽ validate cái reasoning của 2 con ở trên

REVIEW AND EXPORT
Because automated verification eliminates mechanical errors but cannot replace teacher pedagogical judgment, the system must surface verification signals in the teacher review interface for controlled editing, versioned teacher approval, and multi-format export [DEONTIC REASONING].
1. PATTERN RECOGNITION

What is the pattern?
Consequence of this pattern?
Solution?
A teacher usually doesn’t just have the exam paper. They also have the exam files, with/without keys for editing, and the exam papers, with/without keys for grading
Naively displaying the final product is not enough. The teacher needs more mobility and customisability.
Provide student paper view, teacher answer-key view, printable PDF view, and per-question approval/editing.
When a question is modified, its respective answer key usually becomes unusable.
Unverified manual or automated edits risk introducing unverified errors into exported exams.
Implement revision tracking and approval invalidation until edited questions are re-verified.


2. ABSTRACTION
When Blind Solver and Composer disagree on an answer or a true/false sub-statement, a pedagogical or factual defect probably exists in that question [PROBABILISTIC REASONING]. Therefore, complex validation telemetry is abstracted into simple review interface signals: answer agreement indicators, mismatched true/false statement flags, and source warnings to guide teacher hand-verification [ABSTRACTION].
Teachers distribute exams across printing, word-processing, typesetting, and data-exchange workflows, so supported export formats should contain PDF, DOCX, LaTeX, Markdown, TXT, CSV, and JSON.

Stripped-out Information (Irrelevant / Noise)
Core Data Kept (Retained Computational Concept)
• Internal verification logs and solver execution traces


• Diagnostic warnings (agreement indicators, T/F flags)
• Specific UI rendering details for different formats
• Multi-format export (PDF, DOCX, LaTeX, MD, etc.)


ALGORITHMIC DESIGN of the revision and export workflow
Having all of inline question editing, targeted question regeneration, verification-driven revision tracking, verification-driven approval invalidation, and Tectonic compilation, we propose a revision history engine [ALGORITHMIC DESIGN] that operates in the following steps:
    - Step 1: Record every change and maintain version history.
    - Step 2: Enable version preview, version restoration, and recorded-change undo.
    - Step 3: Compile revision-bound PDF previews with compilation diagnostics and preview retry.
    - Step 4: Block export until every edited question is re-verified and receives teacher approval.

WORKSPACE, AND CHAT V3 ORCHESTRATION
Because a teacher manages multiple exams across sessions, browsers, and local environments after completing review and export, the system must encapsulate exam state, and chat pane orchestration, inside a single workspace.
1. PATTERN RECOGNITION

What is the pattern?
Consequence of this pattern?
Solution?
When a teacher types Vietnamese commands in the chat pane, accidental edits, unconfirmed commands, or mismatched form inputs usually happen.
Unsynchronized settings or unconfirmed natural-language actions can lead to unintended workspace changes or out-of-sync states.
Map natural-language commands to state actions, synchronize settings, prompt for confirmation on write edits, and summarize actions.


2. ABSTRACTION
Natural-language prompts and interface variations are abstracted into unified state actions (read-only lookups, edits, matrix sync) to ensure predictable workspace orchestration [ABSTRACTION].

Stripped-out Information (Irrelevant / Noise)
Core Data Kept (Retained Computational Concept)
• Surface-level prompt phrasing variations


• Mapped state actions (lookups, edits, sync)
• Transient user UI state across local sessions
• Synchronized exam state & workspace context


3. REASONING
Because a teacher manages multiple exams across sessions, browsers, and local environments after completing review and export, the system must encapsulate exam state and chat pane orchestration inside a single workspace [DEDUCTIVE REASONING].

4. ALGORITHMIC DESIGN of the Chat V3 orchestration workflow
Having Vietnamese command matching, chat-and-form syncing, mismatch warnings, confirmation prompts, action summaries, and message controls, we propose a Chat V3 workflow [ALGORITHMIC DESIGN] that runs in the following steps:
    - Step 1: Read the teacher's Vietnamese command and understand what it asks for.
    - Step 2: Compare exam matrix settings between the chat pane and detailed form, showing a warning if they conflict.
    - Step 3: Ask for teacher confirmation before write edits, and cancel pending actions if the teacher edits the exam manually.
    - Step 4: Run confirmed actions and show a clear summary of what happened.
Then, the teacher can safely manage setup, review, editing, and export through Vietnamese conversation without accidental edits or out-of-sync settings.

III. ITERATIONS
Before coming up with the final solution, we have already thought of other solutions. These turned out to be sub-optimal, or too inconvenient for practical usage. The superiority of our current solution will be made clear in the final section for benchmarks.
- One-shot baseline generation. We asked one model to generate the entire exam and answer key in a single call. The prototype checked the output format, but it had no independent solver or repair step. In the recorded THPT math benchmark, all three baseline papers passed the format checks, yet only 50 of 66 questions were correct. We kept the baseline as a benchmark and moved to independent verification for exam generation. https://github.com/ndmhuy/ASTRA/commit/42f3244bc886b443aaca795495fb9dcc744a58cd, https://github.com/ndmhuy/ASTRA/blob/e1d7af28c484116124a9e56282f30056df086212/docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md#33-đối-chiếu-lịch-sử-3-seeds-v1--n--66--haiku-45--55
- Retrieval by curriculum labels. We initially asked teachers to choose between curriculum materials and past exam transcriptions. Curriculum searches also required a subject, grade, and chapter, lesson, semester, or topic. This made a simple topic search depend on how the library was organized, and past exam transcriptions lacked verified grade and chapter mappings. We switched to topic-based search across both collections, with optional source filters. https://github.com/ndmhuy/ASTRA/commit/2bdb0ff619891748e1d3d3db10b7d7b9643d7e25
- Verification by a second Blind Solver pass. We ran the Blind Solver again and combined all the warnings from both passes. The loop had no way to distinguish a flaw in the question or answer key from a mistake by the solver. In one recorded 66-question configuration, the extra pass reduced the number of correct questions from 58 to 52 and increased false alarms from 9 to 19. We replaced it with a bounded repair step that sends each flagged question back to the stage responsible for the error. https://github.com/ndmhuy/ASTRA/blob/e1d7af28c484116124a9e56282f30056df086212/docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md
IV. BENCHMARKS
Below are some select key decisions we made in our final version. We felt the need to list them out here and verify our assumptions with benchmarking.
We used the team’s benchmark results to test the decisions behind ASTRA’s final design. The main generation benchmark used three 22-question THPT calculus papers per configuration. Separate retrieval experiments measured whether ASTRA could find relevant sources and whether those sources improved generated drafts.
1. How much better is the multi-agent pipeline than one-shot generation?
All three papers from the historical one-shot baseline passed the format and PDF checks, but only 50 of 66 questions were correct (75.8%). The optimized parallel pipeline with targeted repair produced 65 of 66 correct questions (98.5%), a gain of 22.7 percentage points. It also took about twice as long, averaging 186.2 seconds through PDF compilation versus 93.3 seconds for one-shot generation. This comparison measures the combined effect of the pipeline changes. Within the historical Haiku 5.5 runs, the sequential pipeline already reached 58 of 66 before repair. https://github.com/ndmhuy/ASTRA/blob/e1d7af28c484116124a9e56282f30056df086212/docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md#L45-L91
2. Does a second Blind Solver pass improve the exam?
The discarded loop ran the Blind Solver again and kept warnings from both passes. Correctness fell in all four tested combinations of model and scheduling. In the historical Haiku 5.5 sequential run, correct questions fell from 58 to 52 of 66, while false alarms rose from 9 to 19. The replacement routed each flagged question to the stage responsible for the suspected error. On the optimized pipeline, targeted repair raised the sequential result from 55 to 65 of 66 and the parallel result from 63 to 65 of 66, without making any previously correct question incorrect. One incorrect question still escaped flagging in the final parallel run.https://github.com/ndmhuy/ASTRA/blob/e1d7af28c484116124a9e56282f30056df086212/docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md#L28-L87
3. How much time does parallel generation save?
With targeted repair enabled, sequential and parallel generation both reached 65 correct questions out of 66. Running the sections in parallel and starting each section’s Solver as soon as its draft was ready cut average time through PDF compilation from 223.8 to 186.2 seconds, a 16.8% reduction in this benchmark. https://github.com/ndmhuy/ASTRA/blob/e1d7af28c484116124a9e56282f30056df086212/docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md#L49-L95
4. Can teachers find relevant material by naming the topic alone?
The team’s original benchmarks used different query sets, so I replayed both historical versions on the same 31 topic-only queries from the team’s benchmark. Both used hybrid ranking, the same corpus, the same relevance targets, and the same collection filters. The old label-required search found a relevant result in its top five for 1 of 31 queries and rejected the other 30 for missing subject or grade. The topic-first version returned a relevant result in its top five for 31 of 31. The old version also scored 31 of 31 when given its original wording with the expected labels. The benefit demonstrated here is that teachers can search without supplying those labels. https://github.com/ndmhuy/ASTRA/commit/2bdb0ff619891748e1d3d3db10b7d7b9643d7e25 · results.txt:
Scope-required: a8c338b4c3601f899ec629b27b7537bb4e42d3a1
Topic-first: 2bdb0ff619891748e1d3d3db10b7d7b9643d7e25
Corpus: 8b8fb7b09182b3d9d1eee0b95818027f52ab004d
Both versions used the same 31 known-answer query IDs, topic-first relevance labels, and explicit curriculum/exam collection filters. The scope and topic wording sets come from their respective committed gold files. Hybrid, k=5.
scope 40e1440073fb00c8a7fa50e9dd5c939fe69526e00849c91cffdd7e63f57f0f34 {'status': 'verified', 'verified_by': 'auto-corpus-check-v1', 'total_queries': 31, 'success_queries': 31, 'gap_queries': 0, 'verified_targets': 75, 'verified_passages': 15}
{"wording": "scope", "total": 31, "hits": 31, "gaps": {}, "recall_at_5": 0.8522, "by_collection": {"curriculum": {"hits": 20, "cases": 20}, "exam": {"hits": 11, "cases": 11}}}
{"wording": "topic", "total": 31, "hits": 1, "gaps": {"missing_subject": 27, "missing_grade": 3}, "recall_at_5": 0.0323, "by_collection": {"curriculum": {"hits": 0, "cases": 20}, "exam": {"hits": 1, "cases": 11}}}
topic 40e1440073fb00c8a7fa50e9dd5c939fe69526e00849c91cffdd7e63f57f0f34 {'status': 'verified', 'verified_by': 'auto-corpus-check-v1', 'total_queries': 31, 'success_queries': 31, 'gap_queries': 0, 'verified_targets': 75, 'verified_passages': 15}
{"wording": "scope", "total": 31, "hits": 29, "gaps": {}, "recall_at_5": 0.7769, "by_collection": {"curriculum": {"hits": 18, "cases": 20}, "exam": {"hits": 11, "cases": 11}}}
{"wording": "topic", "total": 31, "hits": 31, "gaps": {}, "recall_at_5": 0.9005, "by_collection": {"curriculum": {"hits": 20, "cases": 20}, "exam": {"hits": 11, "cases": 11}}}
5. Does structured retrieval provide better references than flat search?
On 64 queries, hybrid search recovered 89.7% of the expected references in its top five, compared with 84.1% for BM25 and 86.4% for embedding search. All four tested methods still accepted 3 of 14 out-of-scope queries. In a separate test of 40 THPT math question slots, structured Topic Packs raised curriculum precision from 45.7% to 90.3% and coverage of the four expected reference components from 25% to 100% compared with flat hybrid retrieval. The packs supplied more complete material, with substantially longer context. https://github.com/ndmhuy/ASTRA/blob/83c2263e2ef38bea93887ab25186eef433799922/docs/reports/RAG_BENCHMARK_REPORT.md#L63-L125
6. Does giving the Composer references improve the generated exam?
Across 12 live runs, enabling retrieval raised average Blind Solver agreement on the 12 multiple-choice questions from 11.67 to 12.00 and raised source provenance coverage from 0% to 100%, at an average cost of 21,290 extra Composer tokens per exam. A blinded automated judge scored difficulty alignment at 80.68% without retrieval and 84.85% with it. Only 3 of 12 runs reached final LaTeX export, and only one pair completed in both conditions. In that pair, Solver agreement rose from 17 to 20 of 22. Six of the nine failures involved the Solver’s short-answer contract. The strongest evidence is for better source traceability and higher multiple-choice agreement. An end-to-end reliability improvement remains unverified. https://github.com/ndmhuy/ASTRA/blob/83c2263e2ef38bea93887ab25186eef433799922/docs/reports/RAG_BENCHMARK_REPORT.md#L200-L251

The 98.5% correctness figure applies to the three calculus papers in the pipeline benchmark. The broader subject list, V-ACT, and teacher review time remain outside that measurement. The retrieval replay above is the only new benchmark I ran.


V. FAILURE CASES & ROOM FOR IMPROVEMENT
study case 1:
observation: prompt “toán thpt, chỉ có phần đa thức” cho ra kq fail
hypothesis: nếu đề toán thpt bình thường vẫn có đa thức thì chứng tỏ là info retrieval từ corpus ngu
thực tế: đề toán thpt không có phần đa thức
suy luận: vấn đề ko nằm ở info retrieval, nó nằm ở corpus [ABDUCTIVE REASONING]. Then, it is clear that not every single topic in the entire SGK curriculum has been crawled for our corpus retrieval system.
study case 2:
study case 3:




Hệ thống gợi ý: Hãy ra một đề có nội dung là: Lấy lần lượt hai quả bóng sau đó bỏ lại vào hộp → chưa phải đề Composer
Đề: Lấy 3 quả bóng màu đỏ, hai quả bóng màu xanh (bỏ lại vào hộp) → 
Blind Solver



Problem: Composer thường có xu hướng bám rất sát những câu mẫu (replicate, đổi số liệu,...) -> bị giảm tính đa dạng về đề thi

- Approach Dễ thấy: Nạp một đống đề mẫu vào (nhiều hơn số lượng cần thiết thực tế)
Một đề chỉ cần 10 câu, mình cho nó 30 câu vào context
* Tốn token, phụ thuộc vào data lớn, vẫn có khả năng là nó lặp lại vì không đủ data
Không chọn

– Pattern: Thông thường, giáo viên ra đề không chỉ dựa trên đề mẫu, mà sẽ dựa trên những cái kinh nghiệm về cách thức ra đề, chọn ngữ cảnh (thực tế), chọn nội dung

+ Data: thay vì chỉ một đống câu mẫu
Rất nhiều ngữ cảnh thực tế: trong phòng thí nghiệm, ở trong lớp học, ở nhà,...
Rất nhiều hướng tư duy: cần phân rã dữ kiện, hoặc cần kết nối nhiều thành phần, …
Rất nhiều nội dung ra đề: đại số, tối ưu hoá, hình học,...
-> Cơ chế mutation: thay vì để cho composer tự bốc -> preassign mỗi phần ở trên tạo thành một cái bộ hướng dẫn: VD trong phòng thí nghiệm, cần phân rã dữ kiện, đồ thị
-> Tăng tính đa dạng

Bộ hướng dẫn: trong phòng thí nghiệm, cần kết nối nhiều thành phần, hình học
-> Composer sinh ra: Ở phòng thí nghiệm, có cái bảng (hình chữ nhật), khoảng cách tới các bạn (đường thẳng) -> kết hợp các dữ kiện để giải quyết một vấn đề ? 
Probabilistic:

Subproblem: chuẩn bị dữ liệu quá khó vì không có nhiều đề mẫu để trích xuất đặc trưng
Pattern: Một câu hỏi có nhiều cách để tạo ra: >10 cách để tạo
Câu hỏi xuôi: cho dữ kiện hỏi kết quả
Câu hỏi ngược: cho kết quả, hỏi dữ kiện
Đổi góc nhìn: mình đổi ngữ cảnh
….
Approach: Từ cái câu gốc trong các đề mẫu -> LLM augmented bằng cách áp dụng, biến nó thành những câu cùng bộ hướng dẫn nhưng mà khác nội dung hỏi
 Nội dung rải rác ở các file, nhưng chỉ nên lâý làm tham khảo và đề xuất. Ví dụ về cách phân tích  nhé. Problem: Khi sinh đề chất lượng thì thường cần cung cấp rất nhiều instruction, và agent laị có xu hươngs làm càng giống mẫu khi lượng hướng dẫn càng nhiêuf lamf giảm độ linh hoạt, đa dạng của đề thi. Tôi decompose một câu hỏi thì thuơngf gồm các thành phần. Vậy chỉ cần thu thập thâtj nhiều thuôcj về các set, sau đó mutation theo một correlation phù hơpj là có thể tạo ra đuoực câu hỏi mới. Tuy nhiên để làm đuoực việc hươngs dẫn, sẽ phair abstract những câu đã có trong đề thâtj, gánh năngj xử lí rất lớn. Một cơ chế LLM augmented dựa trên những cacsh tạo câu hỏi thuonưgf gặp... Tốt nhất những cái naỳ đều đuoưcj đưa ra câu minh hoạ nhé, và sau output của app thì nó sẽ là gì laf toots nhất. Initial approach — Cách tiếp cận ban đầu
Ban đầu, tôi xem chatbot như một người sử dụng ứng dụng thay cho người dùng. Thay vì yêu cầu người dùng tự tìm và thao tác các chức năng trên giao diện, chatbot sử dụng LLM để hiểu yêu cầu, xác định chức năng phù hợp và thực hiện thao tác tương ứng.
Đối với nghiệp vụ sinh đề, chatbot cần xác định những mẫu đề Backend hỗ trợ, thu thập các thông tin cần thiết và xác nhận việc sử dụng giá trị mặc định nếu người dùng chưa cung cấp đầy đủ yêu cầu.
Tuy nhiên, sau khi xây dựng nguyên mẫu đầu tiên, tôi nhận thấy việc giao đồng thời nhiệm vụ hiểu ngôn ngữ, nhận diện chức năng và xác định cách thực hiện cho LLM khiến bài toán trở nên phức tạp hơn mức cần thiết.
Từ hạn chế đó, tôi thực hiện bốn thay đổi trong cách thiết kế Agent.
Decision 1 — Thu hẹp bài toán thay vì yêu cầu AI suy luận nhiều hơn
Before
User input → LLM → Discover functionality → Determine execution
After
User input → LLM → Instruction Library → Existing UI handlers


Sau bản thử đầu tiên, mày quan sát thấy phản hồi chậm và AI gặp khó khăn trong việc liên hệ giữa yêu cầu đã hiểu với hành động cần thực hiện.
Bước ngoặt trong suy nghĩ
Mày nhận ra rằng bản chất bài toán có sự bất đối xứng rất lớn:
Người dùng có thể diễn đạt yêu cầu bằng vô số cách.
Nhưng ứng dụng chỉ có một tập hữu hạn các chức năng hợp lệ.
Vậy tại sao lại để AI tự tìm cách giải quyết một bài toán mà tập lời giải đã được xác định từ trước?

A thì thường B

Quyết định
Xây dựng Instruction Library chứa các hành động mà ứng dụng thực sự hỗ trợ. AI không còn phải tự phát minh cách thao tác, mà chủ yếu xác định hành động phù hợp trong tập cho phép.


Khía cạnh
Lập luận thiết kế
Vấn đề
LLM có thể hiểu yêu cầu nhưng vẫn gặp khó khăn khi liên hệ yêu cầu đó với cách ứng dụng thực hiện chức năng.
Nhận định
Không gian diễn đạt của người dùng gần như vô hạn, trong khi tập chức năng của ứng dụng là hữu hạn.
Phương án thay thế
Tiếp tục cung cấp nhiều thông tin về UI và Backend để LLM tự suy luận cách thực hiện.
Quyết định
Xây dựng Instruction Library và sử dụng lại các handler của ứng dụng.
Lý do lựa chọn
Không cần giao cho AI nhiệm vụ tìm lời giải nếu những lời giải hợp lệ đã được hệ thống xác định trước.
Đánh đổi
Instruction Library phải được cập nhật khi chức năng ứng dụng thay đổi; giới hạn hành động không đảm bảo lựa chọn đúng hành động.

Điểm cốt lõi trong tư duy: Tôi không cố giải quyết sự thiếu chính xác bằng cách yêu cầu AI suy nghĩ nhiều hơn, mà thu hẹp không gian quyết định của AI để bài toán trở nên dễ kiểm soát hơn.



Decision 2 — Tách ý định người dùng khỏi hành động thực thi
Before
Natural language → Instruction
After
Natural language → Semantic meaning → Instruction




Khía cạnh
Lập luận thiết kế
Vấn đề
Những yêu cầu có từ vựng tương tự có thể dẫn tới các hành động hoàn toàn khác nhau.
Nhận định
Ý nghĩa của yêu cầu và cách ứng dụng thực hiện yêu cầu là hai vấn đề khác nhau.
Phương án thay thế
Tiếp tục bổ sung instruction descriptions hoặc các quy tắc phân biệt từ khóa.
Quyết định
Xây dựng tầng biểu diễn ngữ nghĩa trung gian trước khi lựa chọn instruction.
Lý do lựa chọn
Cho phép nhiều cách diễn đạt được quy về cùng mục tiêu, đồng thời phân biệt các yêu cầu gần giống nhau nhưng khác bản chất.
Đánh đổi
Phát sinh thêm semantic schema, resolver và validation; có thể tăng lượng token hoặc thời gian xử lý.

Ví dụ ngay trong ASTRA:
User input
Ý định
Cho xem đáp án câu 5
Đọc thông tin đã có
Kiểm tra lại đáp án câu 5
Thực hiện kiểm định
Hướng dẫn cách sửa đáp án câu 5
Cung cấp hướng dẫn
Sửa đáp án câu 5
Thực hiện chỉnh sửa
Đừng sửa đáp án câu 5
Bảo toàn trạng thái hiện tại

Bước ngoặt trong suy nghĩ
Mày nhận ra rằng instruction là cách hệ thống thực hiện một việc, nhưng không phải cách mô tả chính xác điều người dùng muốn.
Quyết định
Thay vì xử lý trực tiếp hàng nghìn cách diễn đạt, đưa chúng về một không gian mục tiêu ngữ nghĩa có cấu trúc. Sau đó sử dụng logic của hệ thống để chuyển mục tiêu đó thành hành động phù hợp.


Điểm cốt lõi trong tư duy: Thay vì tiếp tục mở rộng số lượng quy tắc trên đầu vào ngôn ngữ tự nhiên, tôi thay đổi cách biểu diễn bài toán để giảm sự nhập nhằng trước khi thực thi.





Decision 3 — Nghiên cứu không gian vấn đề trước khi tiếp tục cải tiến thuật toán
Before — Reactive development
Implement → Encounter failure → Patch → Repeat
After — Dataset-informed development
Study user needs → Construct scenarios → Discover patterns → Improve interpretation


Sau khi có semantic understanding, mày có thể tiếp tục phát triển theo cách thông thường: gặp input nào không hiểu thì bổ sung cách xử lý input đó.
Nhưng cách này có một hạn chế cơ bản. Nó luôn đi sau vấn đề.
Bước ngoặt trong suy nghĩ
Thay vì hỏi:
Chatbot chưa hiểu câu nào?
Mày chuyển sang hỏi:
Trong quá trình soạn đề, những mục tiêu và tình huống nào có thể phát sinh đối với người dùng?
Đây là hai phương pháp tiếp cận hoàn toàn khác nhau.
Cách đầu tiên bắt đầu từ những lỗi đã xuất hiện. Cách thứ hai bắt đầu từ cấu trúc của bài toán cần giải quyết.
Quyết định
Xây dựng dataset bao phủ các chức năng, nhu cầu, cách diễn đạt, tình huống mơ hồ và các trường hợp dễ nhầm lẫn. Từ đó khám phá những pattern chung để phát triển cơ chế hiểu input.
Giá trị không nằm ở việc có một bộ dataset thật nhiều câu. Giá trị nằm ở việc sử dụng dataset để phát hiện:
Các yêu cầu khác cách diễn đạt nhưng cùng bản chất.
Các yêu cầu giống từ khóa nhưng khác mục đích.
Những trường hợp cần dữ liệu trạng thái để giải quyết.
Những trường hợp không thể quyết định chắc chắn.
Những pattern đủ ổn định để xử lý bằng thuật toán.


Khía cạnh
Lập luận thiết kế
Vấn đề
Liên tục sửa những input chưa xử lý được khiến quá trình phát triển phụ thuộc vào các lỗi tình cờ được phát hiện.
Nhận định
Những nhu cầu của người dùng có thể được nghiên cứu có hệ thống từ nghiệp vụ và chức năng của ứng dụng.
Phương án thay thế
Tiếp tục kiểm thử thủ công và bổ sung quy tắc mỗi khi phát hiện lỗi mới.
Quyết định
Xây dựng trước một dataset tình huống bao phủ các nhu cầu, cách diễn đạt và trường hợp dễ nhầm lẫn trong ASTRA.
Lý do lựa chọn
Phát hiện cấu trúc chung của input thay vì chỉ xử lý từng biểu hiện riêng lẻ của vấn đề.
Đánh đổi
Tăng công sức nghiên cứu ban đầu; có nguy cơ overfitting nếu dùng cùng một dataset để phát triển và đánh giá.

Điểm cốt lõi trong tư duy: Tôi thay đổi thứ tự phát triển. Thay vì xây giải pháp rồi chờ vấn đề xuất hiện, tôi chủ động khám phá không gian vấn đề trước khi tiếp tục thiết kế giải pháp.
Đây không phải việc huấn luyện lại LLM. Dataset được sử dụng để nghiên cứu và cải thiện cơ chế hiểu input của Agent.







.

1. Problem Definition — Định nghĩa vấn đề
ASTRA là ứng dụng hỗ trợ giáo viên soạn thảo, kiểm định, chỉnh sửa và hoàn thiện đề thi bằng AI. Tuy nhiên, dù ứng dụng đã cung cấp những chức năng cần thiết, người dùng vẫn phải biết chức năng nào cần sử dụng, nằm ở đâu và thực hiện theo trình tự nào để đạt được mục tiêu.
Điều này tạo ra khoảng cách giữa điều người dùng muốn đạt được và những thao tác người dùng phải thực hiện.
Chatbot Agent được xây dựng nhằm thu hẹp khoảng cách đó. Thay vì yêu cầu giáo viên tìm hiểu cách vận hành ứng dụng, Agent cho phép họ diễn đạt mục tiêu bằng ngôn ngữ tự nhiên, sau đó chủ động điều phối các chức năng phù hợp của ASTRA, từ lúc tiếp nhận yêu cầu cho đến khi đạt được kết quả hoặc gặp một bước bắt buộc cần sự quyết định của giáo viên.

Câu hỏi trọng tâm cần giải quyết
Làm thế nào để chuyển những yêu cầu đa dạng, không có cấu trúc của người dùng thành các chuỗi hành động chính xác, hợp lệ trong ứng dụng, đồng thời giảm tối đa thao tác thủ công, thời gian chờ và chi phí sử dụng AI?
Mục tiêu cuối cùng không phải tạo ra một chatbot có khả năng trò chuyện tốt hơn, mà là tạo ra một Conversational Agent có khả năng thực hiện công việc thay cho người dùng.
Nói theo đúng ý tưởng ban đầu của mày: Agent là một cánh tay của người dùng bên trong ASTRA.


 các problem lânf lượt là a. xử lí input đa dạng file b, c da dạng hoá đề thi và giamr lệ thuôcj vào cần nguồn data lớn. c. Chọn architecture, model, effort, chức năng làm gì, vì sao. e. Giusp ngươif dùng tiết kiệm thời gian và có hướng dẫn sử dụng.

## User input 2

Việc của bạn là hãy điêuf phối thông qua agent workbench các worker xingchi work. Tạo ra cho tôi một slide và mạch nội dung có đầy đủ evaluation. Yêu câù, sau khi viết, có các reviewer độc lập theo các tiêu chí ví dụ như là độ dễ hiêur (nên cho nhiều reviewer đóng giả nhieuè loại nguoừi khác nhau). Và conf nên có một agent đọc từ đầu đến cuôis không có context cold-read. Tương đối là như vậy, Review đến khi ra kết quả cuối cùng cho tôi

## User input 3

quá trình viết cũng nên chia phần ra nhé, cho các worker, không nên tự môtj mình session này viết, các worker crossheck lẫn nhau. Về bài cho thấy nội dung có phải dùng nhiều công sưcs là tốt

## User input 4

mở cái thư mục đó đi

## User input 5

mở cái thư muck, sau đó chuẩn bị nó vao google drive của toi và cho toi link

## User input 6

sao tôi thấy pptx bị lỗi vậy, và vẫn chưa có drive

## User input 7

Review từ tôi: Slide bạn làm không còn giữ được cái mạch tư duy

## User input 8

Stop để tôi hướng dẫn

## User input 9

Quan trọng nhất là phải giữ được cái mạch tư duy, break vấn đề này ra ấy. Và nội dung phải là tiếng Anh. Không được có gì liên quan đến Lecturing, nó chỉ là share một phần bộ khung và ý tưởng nên tôi muốn nhờ bạn có context thôi. Please trước tiên hãy sửa cái slide cũ theo feedback ảnh chụp của thâỳ, xong rồi mới gắn thêm các feature mới. Cái mạch thế này nhé. A. Problem Definition I. Human Language Problem Statement (mô tả bài toán bằng ngôn ngữ thân thiên với tất cả mọi người, cho biết app làm được gì), kèm ví dụ minh hoạ (Request: "Tạo đề ..." Nhận về: ...)  II. Formal specification of The Problem (trình bày dưới định dạng Given..., .... và một sơ đồ Input bên trái Output bên phải và các thứ khác cần định nghĩa rõ ra) Với input cần giúp tôi chia ra input từ người dùng và input từ app (corpus và những dữ liệu preprocessed) (this is also Decomposition of the Problem) II.2 Abstraction of the Input/Output (chi ra cái định dạng có thể của input/output xong khái quát nó lại, ví dụ như input đều là ngôn ngữ tự nhiên...) B. Computational Thinking (How we solve the problem) I. Pattern Recognition (3 pattern được đề ra, chỉ rõ mối quan hệ của nó, nôm na ra đề là một quá trình tổng hợp kiến thức dựa trên những khuôn mẫu tuoưng đối cố định) II. From Pattern To Abstraction III. Decomposition (we can devide into ... subproblems based on functionalities, hoặc gì đó khác dựa vào những cacsh trên slide) Tôi đề xuất 1. Exam modeling (mô hình hoá một đề thi) 2. Xử lí input 3. Lên kế hoạch ra đề và retrieve knowledge 4. Pipeline generation and verification 5. Wrapper (workspace, AI chatbot...) Đó là cái sườn ban đầu như vậy, bạn phải giữ lại toàn bộ những gì thuộc về tôi ma tôi đã đưa input cho thay vì cố viết lại. Cần chia subagent xử lí từng phần để không loạn context trước và các file input trong khi tôi phân tích mạch của những phần sau. Vẫn được sử dụng diagram với những phần cần dễ hiểu mà và khuyến khích dùng table và diagram, và có thể trích xuất giúp tôi những cái minh chứng trong app ASTRA /Users/huynguyen/Downloads/ASTRA_Final_Classroom_EN.pptx

## User input 10

Ê không, Cái group1 đầu tiên mới là slide cũ, đây là cái mới tôi gưir kèm minh chứng. Làm ơn hãy chia ra và đọc lại tất cả input ban đầu đi