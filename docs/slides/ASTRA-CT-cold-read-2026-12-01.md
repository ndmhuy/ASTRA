> Lưu ý: subagent đọc deck lúc ~12:29–12:35, TRƯỚC đợt sửa phần multi-agent. Các mục về pl_s2, pp_s03, pp_s04, pp_s10, pp_s11, pp_s12 (#35, #36, #57 dòng 2, #61, #62, #67-#70, #76) đã được xử lý hoặc đổi nội dung sau đó; các mục khác chưa sửa. Số slide trong báo cáo là số cũ, hãy tra theo objectId.

# Đọc nguội deck ASTRA (86 slide)

Nguồn duy nhất là deck (chỉ đọc, không sửa gì). Chữ của slide 58, 60, 69, 70, 72–77 nằm trong ảnh, tôi đọc và chép từ thumbnail. Mỗi slide chỉ được đánh giá dựa trên những gì đứng trước nó, trừ các mục mâu thuẫn chéo (ghi ở slide chính, có dẫn slide liên quan). Mọi ví dụ do tôi đề xuất đều ghi "(minh họa)"; không có số đo nào được bịa, số trong phần sửa là số của deck hoặc phép tính lại từ số của deck.

## Số lượng

- Tổng: 102 mục
- Mức độ: HIGH 48, MEDIUM 44, LOW 10
- Loại (một mục có thể mang 2 loại): A 60, B 32, C 13, D 44

A = lập luận / mâu thuẫn; B = quá kỹ thuật / khó hiểu; C = thiếu ví dụ; D = bằng chứng không rõ.

## Mạch bài nói như tôi hiểu được

Giáo viên đưa yêu cầu, ma trận đề và tài liệu; ASTRA trả ra đề và đáp án đã được duyệt, cho một số môn THPT và V-ACT. Nhóm chia hệ thống làm 5 phần (phần này được trình bày hai lần: bản ngắn ở slide 13–23, bản dài từ slide 24). Phần 1: mô hình hóa đề (Paper/Section/Group/Question) và đọc file thành 4 "container". Phần 2: mỗi câu là một dòng kế hoạch, lấy "topic pack", rồi đổi "brief" (reasoning, setting, rule) để câu hỏi đa dạng; phần đa dạng gần như chưa đo. Phần 3: một lần gọi model sai khoảng 1/4 số câu, nên tách thành Composer, Illustrator, Blind Solver, Reviewer; chạy song song thì nhanh hơn; vòng sửa v1 làm đề tệ đi, v2 đạt 98.5%, nên chọn Haiku 5.5 song song + v2. Sau đó bài nhảy sang chatbot: giới hạn hành động trong một thư viện lệnh, hiểu ý định, xử lý cục bộ khi được; kết luận chỉ nói về chatbot.

Những chỗ tôi mất mạch: (1) Component 4 "Review and export" làm gì không bao giờ được trình bày, dù tựa kết luận là "The teacher stays in control". (2) Cấu hình cuối cùng của pipeline có đáng tin không: bước nhảy lên 98.5% đi cùng việc đổi từ một bộ chạy sang "Suite B" không được định nghĩa. (3) "Đúng" nghĩa là gì và ai chấm. (4) Chatbot cuối cùng chạy hybrid hay LLM-first. (5) Q1 đang là bài "có hoàn lại" hay "không hoàn lại".

## 10 việc cần sửa nhất (theo thứ tự)

1. **Slide 77 (và 76): rút hoặc sửa tuyên bố "wins all 4 tiers" và phần so với Opus.** Opus không hề chạy v2/Suite B; "~11–39% slower" ngược với các bảng (Opus nhanh hơn Haiku 5.5 ở mọi hàng); "~33–52% more tokens" không khớp bảng nào; "13/13" không có ở đâu; hàng thắng không gắn cờ câu sai còn lại (0/1); 186.2s không phải nhanh nhất; 161k token là cao; không có số tiền nào.
2. **Slide 76: tách tác động của vòng v2 khỏi việc đổi suite.** Cùng tên cấu hình Parallel L0: 54/66 (slide 73) và 63/66 (slide 76) khi chưa có vòng sửa. Ở cấu hình được chọn, v2 chỉ sửa +2 câu. "+12" là cộng hai cấu hình khác nhau; Seq+v2 vẫn còn 2 false alarm.
3. **Thêm một slide "thí nghiệm" trước con số benchmark đầu tiên (trước slide 41):** đề nào, đầu vào gì, model nào, mấy lần chạy, "correct" là gì, ai chấm, đáp án chuẩn từ đâu, ± là gì, Suite A/B, L0/L1, FP, n=1, và "exact math check" có phải cũng là bộ chấm không.
4. **Slide 69–70: không gán phần cải thiện cho "blind".** Slide 67 nói cả 4 ô đều "Not measured". "0% caught" của baseline là đúng theo định nghĩa (không có bộ kiểm). Ví dụ bịa 0.36/0.30 bị gắn tỉ lệ thật 84.6%–92.3%. Accuracy tăng khi chưa sửa câu nào mà không được giải thích.
5. **Đóng cấu trúc bài:** thêm Component 4, nối sang Component 5, xóa hoặc điền slide 22, 23, 55; kết luận (slide 86) phải trả lời bài toán sinh đề ở slide 2, không chỉ chatbot.
6. **Gộp hai bản "bốn trụ cột" (slide 13–23 và 24 trở đi)** và thống nhất thứ tự: slide 24 nói Pattern → Abstraction → Decomposition → Algorithm, phần lớn bài lại làm khác. Slide 21 coi benchmark/cost là "noise" trong khi cả phần 3 dựa vào chúng.
7. **Slide 82–85: nói rõ chatbot nào được chọn.** Hybrid (30/38) kém LLM-first (34/38), nhưng slide 82, 83 giới thiệu hybrid như thiết kế hiện tại. "7/7" là nhóm chọn sau khi chạy; "17 → 12 actions" và "6/40 → 19/40" không có mô tả thí nghiệm.
8. **Một running example duy nhất, viết đủ đề.** Q1 chưa bao giờ được in trọn vẹn; slide 70 đổi thành "no replacement" nên 9/25 từ đáp án đúng thành lỗi. Sửa luôn câu Hóa mơ hồ ở slide 29.
9. **Slide 45, 49, 50: sửa bằng chứng và phép đếm của phần 2.** "25% → 100%" không nói 4 phần là gì; "1 → 31 of 31" mà hệ cũ cũng 31/31 khi có nhãn; "30 sample papers = at most 30 questions" sai đơn vị; 60 brief rồi 64 card.
10. **Làm đọc được slide 58, 69, 73, 74, 76, 77:** bảng 5–11 cột chữ rất nhỏ khi chiếu, đầy thuật ngữ chưa giải thích. Mỗi slide giữ 1 so sánh, 3–4 cột, bảng đầy đủ chuyển vào phụ lục. Sửa thứ tự và số trang trong ảnh (02,03,04,05,06,06,07,09,08,09).

## Slide không xem được

Không có. Đã xem thumbnail cả 86 slide (slide chỉ có ảnh xem ở bản 1600px). Slide 12, 22, 23, 55 gần như chỉ có tiêu đề. Thumbnail không cho thấy animation hay lời nói kèm theo; tôi không đọc speaker notes vì khán giả không thấy.

## Chi tiết theo slide


### Slide 1 · `h7c0ebb8ea1bded7d_12_0` · ASTRA (bìa)

**#1 [LOW] [A]**
- Trích: "01 Specify · 02 Generate · 03 Verify · 04 Approve"
- Vì sao người nghe lạc: Bìa hứa 4 bước; sau đó là 5 component, 5 step, rồi chuỗi 5 bước Input/Compose/Draw/Solve/Review. Không có bảng đối chiếu.
- Cách sửa: Dùng một bộ tên, hoặc thêm một dòng ánh xạ 4 bước này vào 5 component.


### Slide 2 · `h7c0ebb8ea1bded7d_12_26` · Problem definition: Human-language

**#2 [LOW] [A]**
- Trích: "produce reviewed student papers and reviewed teacher answer keys"
- Vì sao người nghe lạc: Không rõ ai "review": AI, giáo viên hay cả hai. Cũng chưa nói vấn đề hiện tại là gì (tốn thời gian? sai đáp án?).
- Cách sửa: Thêm một câu nỗi đau và viết "AI-checked, then teacher-approved". Không cần số nếu chưa đo.


### Slide 3 · `h7c0ebb8ea1bded7d_22_45` · Problem definition: Example

**#3 [MEDIUM] [C+B]**
- Trích: "User types: “hóa thpt, chỉ có phần hóa hữu cơ”"
- Vì sao người nghe lạc: Không dịch câu tiếng Việt; ví dụ chỉ có đề ra, không có ma trận, tài liệu hay đáp án, trong khi slide 2 hứa cả ba.
- Cách sửa: Thêm bản dịch ("high-school chemistry, organic only") và một câu kèm đáp án, lời giải. Ví dụ (minh họa): Câu 1 → B, vì là ester.


### Slide 4 · `h7c0ebb8ea1bded7d_22_59` · Problem definition (Formal): Inputs

**#4 [HIGH] [A]**
- Trích: "supplemental files in PDF, DOCX, CSV, TXT, MD, or JSON"
- Vì sao người nghe lạc: Không có định dạng ảnh. Từ slide 30, file A của running example là "photographed exam matrix", cả phần 1b bàn về đọc ảnh (slide 6 cũng không có ảnh). Giám khảo sẽ hỏi hệ thống có nhận ảnh không.
- Cách sửa: Thêm các định dạng ảnh thực sự được hỗ trợ vào slide 4 và 6, hoặc đổi ví dụ sang PDF scan.


### Slide 5 · `h7c0ebb8ea1bded7d_22_71` · Problem definition (Formal): Outputs

**#5 [MEDIUM] [A]**
- Trích: "Export formats | PDF, DOCX, LaTeX, Markdown, JSON."
- Vì sao người nghe lạc: Slide 6 lại ghi đề học sinh: .pdf, .docx, .tex, .md; đáp án giáo viên chỉ .json. Slide 5 mô tả bản giáo viên là đề đầy đủ có lời giải; một file .json không phải thứ giáo viên đọc.
- Cách sửa: Một bảng: loại đầu ra × định dạng; tách "teacher paper" khỏi "key data (JSON)".


### Slide 6 · `h7c0ebb8ea1bded7d_22_82` · ABSTRACTION of Problem Definition into Formal Specifications (1)

**#6 [LOW] [B]**
- Trích: "ABSTRACTION of Problem Definition into Formal Specifications"; "Teacher prompts | string"
- Vì sao người nghe lạc: Liệt kê đuôi file không cho thấy đã trừu tượng hóa điều gì (giữ gì, bỏ gì).
- Cách sửa: Đổi tiêu đề thành "Formal I/O spec", hoặc thêm cột "bỏ qua gì".


### Slide 7 · `h7c0ebb8ea1bded7d_22_115` · ABSTRACTION ... Formal Specifications (2)

**#7 [HIGH] [A]**
- Trích: "Data Spec: Questions" (các trường: format, group, metadata, difficulty, visual, options)
- Vì sao người nghe lạc: Schema câu hỏi không có trường nội dung/đề bài (stem), trong khi slide 27 nói mỗi câu có "one type, one stem and one key". Cũng không có trường "mistake behind each wrong option" mà slide 25–26 bảo phải giữ, cũng không có passage dùng chung.
- Cách sửa: Thêm stem, shared stimulus, option rationale. Đối chiếu từng mục "We keep" của slide 26 với một trường.

**#8 [MEDIUM] [B+C]**
- Trích: "pair<enum, array<question>>"; "object<TikZ: string, asset: string, caption: string> | null"
- Vì sao người nghe lạc: Ký hiệu kiểu dày đặc; "enum" không nói có giá trị nào; TikZ chưa giải thích.
- Cách sửa: Thay bằng một câu hỏi mẫu dạng JSON (minh họa) và chú thích "TikZ = code vẽ hình trong LaTeX".


### Slide 8 · `h7c0ebb8ea1bded7d_22_129` · ABSTRACTION ... Formal Specifications (3)

**#9 [MEDIUM] [B]**
- Trích: "Blind Solver agreement | boolean"
- Vì sao người nghe lạc: Blind Solver chưa được giới thiệu (tên vai trò xuất hiện ở slide 20, giải thích ở slide 64).
- Cách sửa: Ghi "Independent AI re-solve agrees (boolean)".


### Slide 9 · `h7c0ebb8ea1bded7d_22_151` · Problem scope

**#10 [MEDIUM] [B]**
- Trích: "THPT: (...) V-ACT: (120 questions ...)"
- Vì sao người nghe lạc: THPT và V-ACT không được giải thích; giảng viên ngoài cuộc có thể không biết là kỳ thi nào.
- Cách sửa: Mỗi từ một dòng: tên đầy đủ và một câu mô tả.


### Slide 10 · `h7c0ebb8ea1bded7d_22_160` · Problem scope

**#11 [MEDIUM] [D]**
- Trích: "standardised format exam papers, which are highly demanded"
- Vì sao người nghe lạc: Không nói ai cần, cần bao nhiêu, nguồn nào.
- Cách sửa: Dẫn nguồn, hoặc ghi là nhận định của nhóm; bỏ "highly demanded" nếu không có gì dẫn.


### Slide 11 · `h7c0ebb8ea1bded7d_22_169` · Problem scope

**#12 [MEDIUM] [D+A]**
- Trích: "Informatics, Technology, and Economics & Law Ed.: Not enough reference materials and sample exams compared to other subjects"; "Literature: Not in multiple-choice format"
- Vì sao người nghe lạc: "Không đủ" theo ngưỡng nào, đếm thế nào? Lý do loại môn không được nối với năng lực hệ thống.
- Cách sửa: Nêu tiêu chí (ví dụ cần có đề mẫu công khai đúng định dạng) và số đếm nếu thật sự đã đếm; nếu chưa thì ghi "team judgement".


### Slide 15 · `h7c0ebb8ea1bded7d_22_256` · DECOMPOSITION of task into smaller components

**#13 [HIGH] [A]**
- Trích: "How do we confirm that the information we put in the exams is correct? | 2. KNOWLEDGE RETRIEVAL"
- Vì sao người nghe lạc: Retrieval chỉ cấp tài liệu, không xác nhận đúng; xác nhận là việc của component 3. Chính slide 45 viết "exam correctness is not yet proven by it".
- Cách sửa: Đổi câu hỏi thành "Where do the facts come from?" và gán câu "is it correct?" cho component 3.


### Slide 16 · `h7c0ebb8ea1bded7d_22_272` · ALGORITHMIC DESIGN of the core workflow

**#14 [MEDIUM] [B]**
- Trích: "Encapsulate exam state and chat orchestration in one workspace."; "Surface verification signals in the review UI"
- Vì sao người nghe lạc: Dày thuật ngữ. "Step 5" là gói trạng thái, không phải bước kế tiếp trong thuật toán.
- Cách sửa: Viết lời thường và vẽ sơ đồ; tách workspace/chat ra khỏi chuỗi bước.


### Slide 17 · `h7c0ebb8ea1bded7d_22_299` · PATTERN RECOGNITION – Input intake

**#15 [MEDIUM] [A+D]**
- Trích: "Build a validated file-parsing and management pipeline."; "Teachers frequently upload and edit files"
- Vì sao người nghe lạc: "Frequently" không có quan sát nào đi kèm; "Solution" chỉ nhắc lại nhu cầu. Nội dung này được kể lại theo cách khác ở slide 25 và 33–35.
- Cách sửa: Bỏ slide 17–21, hoặc biến thành một slide mục lục.


### Slide 18 · `h7c0ebb8ea1bded7d_22_311` · ABSTRACTION – Input intake

**#16 [HIGH] [A]**
- Trích: "Stripped-out ... • Surface-level subject labels"
- Vì sao người nghe lạc: Phạm vi chia theo môn (slide 9–11), kế hoạch cần topic theo môn, vậy mà nhãn môn bị coi là nhiễu. Hai dòng không ghép với nhau và không có lý do.
- Cách sửa: Nói rõ nhãn nào bị bỏ và vì sao, hoặc dùng bảng "keep / because" như slide 26 và bỏ slide này.


### Slide 19 · `h7c0ebb8ea1bded7d_22_325` · PATTERN RECOGNITION – Knowledge retrieval

**#17 [MEDIUM] [B+C]**
- Trích: "context-aware passage splitting"; "fixed-size text chunking"; "corpus indexing"
- Vì sao người nghe lạc: Chưa giải thích chunking/indexing; không có ví dụ một đoạn bị cắt sai.
- Cách sửa: Ví dụ (minh họa): đề bài ví dụ ở đoạn 1, điều kiện "có hoàn lại" rơi sang đoạn 2.


### Slide 20 · `h7c0ebb8ea1bded7d_22_342` · PATTERN RECOGNITION – Generation pipeline

**#18 [HIGH] [D+A]**
- Trích: "A single generator model often becomes overloaded ... leading to errors or missing answers." và "In real-world exam authoring, ... are distinct cognitive tasks."
- Vì sao người nghe lạc: Khẳng định nguyên nhân (quá tải) không có bằng chứng. Từ "người làm các việc khác nhau" không suy ra được "model bị quá tải". 4 vai trò xuất hiện đột ngột, chưa định nghĩa.
- Cách sửa: Ghi là giả thuyết, hứa kiểm tra ở benchmark; hoặc bỏ vì slide 59–66 đã kể lại.


### Slide 21 · `h7c0ebb8ea1bded7d_22_350` · ABSTRACTION – Generation pipeline

**#19 [HIGH] [A]**
- Trích: "Stripped-out Information (Irrelevant / Noise): Passive telemetry collection (provider usage, execution timing, cost traces, benchmarks)"
- Vì sao người nghe lạc: Gọi timing, cost, benchmark là nhiễu, trong khi bậc 3 của tiêu chí (slide 58) và toàn bộ slide 60–77 chọn cấu hình bằng chính các số này.
- Cách sửa: Ghi "không nằm trong logic sinh đề, nhưng được ghi để đánh giá", hoặc xóa slide.


### Slide 22 · `h7c0ebb8ea1bded7d_22_360` · REASONING & ELABORATION

**#20 [MEDIUM] [A]**
- Trích: "What do these components do?" (thân slide trống; slide 23 cũng vậy)
- Vì sao người nghe lạc: Hai slide chỉ có câu hỏi, không có câu trả lời trên màn hình; ngay sau đó bài bắt đầu lại từ Part 1a.
- Cách sửa: Điền một bảng component → việc → lý do, hoặc xóa slide 22–23.


### Slide 24 · `em_s0` · Part 1a · Exam modeling

**#21 [HIGH] [A]**
- Trích: "Our reasoning chain: Pattern recognition → Abstraction → Decomposition → Algorithmic design"
- Vì sao người nghe lạc: Slide này tự gắn nhãn DECOMPOSITION; slide 13–16 đã làm decomposition rồi algorithm trước pattern; slide 30–32, 40–42, 56–57 cũng mở bằng decomposition. Phần chatbot dùng thứ tự khác nữa. Người nghe môn CT sẽ bắt ngay.
- Cách sửa: Nói rõ chuỗi là vòng lặp (decompose → với mỗi phần: pattern → abstraction → algorithm), hoặc sắp lại cho đúng. Nói với khán giả rằng 13–23 là tổng quan nếu giữ lại.


### Slide 25 · `em_s1` · What repeats from one exam to the next?

**#22 [MEDIUM] [D+B]**
- Trích: "Exam families usually keep the same sections..."; "Exam authors often write wrong options that copy a typical student mistake."
- Vì sao người nghe lạc: "Usually/often" không nói đã xem bao nhiêu đề. "Exam families" khó hiểu.
- Cách sửa: Ghi nguồn quan sát (đề nào đã xem), hoặc ghi "design assumption"; đổi "families" thành "exam types (e.g. THPT Chemistry)".


### Slide 27 · `em_s4` · Split the exam into four levels

**#23 [MEDIUM] [A+C]**
- Trích: "Section | ... | Part I: multiple choice" và "Question | ... | Molar mass of CH₃COOH in g/mol? → 60"; "Group | ... Passage on ethanoic acid"
- Vì sao người nghe lạc: Ví dụ câu hỏi là điền số nhưng nằm dưới phần trắc nghiệm; câu này không cần passage nên không minh họa vì sao Group không được tách. "stem" chưa giải thích.
- Cách sửa: (minh họa) Viết một passage 2 câu về dung dịch CH₃COOH và 2 câu bắt buộc dùng dữ kiện trong đó; chú thích stem = lời dẫn câu hỏi.


### Slide 29 · `em_s8` · One checklist, different details

**#24 [HIGH] [A+C]**
- Trích: "Constructed example: Which functional group is in CH₃COOH?" A "Hydroxyl", C "Carboxyl" = "Correct: this is the key"
- Vì sao người nghe lạc: Câu có thể bị cãi là có hai đáp án: nhóm carboxyl chứa phần OH và C=O, và đề không hỏi "nhóm chức đặc trưng của acid". Một bài nói về phát hiện câu mơ hồ mà ví dụ lại mơ hồ. D "mixes up nitrogen and oxygen groups" là bẫy yếu.
- Cách sửa: (minh họa) "Which functional group makes CH₃COOH a carboxylic acid?" và chọn các bẫy không phải là một mảnh của đáp án, hoặc giải thích vì sao A sai.

**#25 [MEDIUM] [B]**
- Trích: "1 Read the slot → 2 Pick the right author → 3 Draft → 4 Build the key → 5 Check the type’s rule"
- Vì sao người nghe lạc: "slot" và "author" chưa định nghĩa; "author" là model, prompt hay người? Ví dụ không đi qua 5 bước.
- Cách sửa: Định nghĩa slot = một chỗ trống trong đề (loại, chủ đề, điểm); gắn ví dụ vào từng bước.


### Slide 31 · `ip_s2` · Obvious option: do not split at all

**#26 [MEDIUM] [A]**
- Trích: "Before splitting, we test the simplest design" và "Judged by design reasoning; not tested."
- Vì sao người nghe lạc: Hai câu trái nhau ngay trên một slide.
- Cách sửa: Đổi "we test" thành "we consider".


### Slide 32 · `ip_s3` · One call hides four different jobs

**#27 [MEDIUM] [D]**
- Trích: "How one call fails on our Chemistry example"
- Vì sao người nghe lạc: Viết như kết quả đã thấy, nhưng slide trước nói chưa thử.
- Cách sửa: Đổi tiêu đề cột thành "How it could fail".


### Slide 33 · `ip_s4` · Patterns: what each file is for

**#28 [MEDIUM] [D]**
- Trích: "Teachers often upload ..." / "Teachers usually upload ..." (10 pattern ở slide 33–35)
- Vì sao người nghe lạc: 10 "pattern" đều có often/usually mà không có số file, nguồn, hay phỏng vấn giáo viên. Pattern recognition không có dữ liệu thì chỉ là giả định.
- Cách sửa: Ghi tập quan sát (file nào, ở đâu), hoặc gắn nhãn "assumed from development".


### Slide 35 · `ip_s5b` · Patterns: reading difficulty (2 of 2)

**#29 [LOW] [B]**
- Trích: "Codes can be misread as question counts."; "exceed what one task can read"
- Vì sao người nghe lạc: Không biết "codes" là mã gì; "one task" là gì.
- Cách sửa: Thêm hình ô tiêu đề gộp (minh họa) và viết "more than one model call can take".


### Slide 36 · `ip_s7` · Keep four things from any input

**#30 [MEDIUM] [B]**
- Trích: "Planner / receives all four"; "Addressed rows"; "Four containers"
- Vì sao người nghe lạc: Planner chưa được giới thiệu (phần 2 mới nói); "addressed rows" không hiểu được.
- Cách sửa: Thêm "Planner = bước lập kế hoạch từng câu (Component 2)"; viết "rows with their position (Q01…)".


### Slide 37 · `ip_s8` · A routed, step-by-step reading process

**#31 [LOW] [B]**
- Trích: "A routed, step-by-step reading process"; "a small AI step, only if unavoidable"
- Vì sao người nghe lạc: "routed" và "small AI step" mơ hồ; "image reading" cũng có thể là AI.
- Cách sửa: Nói rõ bộ đọc nào dùng model nào, và điều kiện chuyển bậc.


### Slide 38 · `ip_s9` · Worked example: Chemistry, organic only

**#32 [MEDIUM] [A]**
- Trích: "We never invent what the matrix did not say." và "Q08 level stays unknown; estimate: medium."
- Vì sao người nghe lạc: Người nghe thấy "không bịa" đi cùng "ước lượng medium". Không rõ planner dùng giá trị nào. "12 items" cũng không nói tương ứng cấu trúc đề nào (đề mẫu slide 3 nói câu 1–18).
- Cách sửa: Viết "Estimates are labelled and never replace the matrix value; teacher confirms Q08". Ghi 12 items chỉ là ví dụ.


### Slide 39 · `ip_s10` · Why these steps: earlier failures

**#33 [HIGH] [A+D]**
- Trích: "Each part of the algorithm answers a recorded failure" và "Trusted the parsed matrix. → A person confirms the matrix."
- Vì sao người nghe lạc: Chỉ có 4 dòng cho 6 bước (Inventory, Role không có lỗi nào). Bước "người xác nhận ma trận", một thay đổi quan trọng, không có trong thuật toán 6 bước ở slide 37. "Costly and opaque" không có số; không biết bao nhiêu file bị ảnh hưởng, đã kiểm lại chưa.
- Cách sửa: Thêm bước "Teacher confirms matrix" vào sơ đồ 37; đổi lời thành "Four recorded failures and the change each caused"; mỗi dòng ghi bước tương ứng.


### Slide 40 · `pl_s1` · Component 2 · Knowledge retrieval and planning

**#34 [HIGH] [A+C]**
- Trích: "We follow Q1: draw from 3 red and 2 blue balls."
- Vì sao người nghe lạc: Running example nhảy từ Hóa hữu cơ sang xác suất không báo trước. Đề đầy đủ của Q1 (rút mấy bi, có hoàn lại không, hỏi gì, các lựa chọn) không bao giờ được in trên một chỗ, dù slide 41–54 liên tục dựa vào nó.
- Cách sửa: (minh họa) In trọn: "A box has 3 red and 2 blue balls. Draw twice, putting the ball back. P(both red)? A. 9/25 (key) B. 3/10 (forgets replacement) C. ... D. ...". Báo trước rằng chuyển sang Toán.


### Slide 41 · `pl_s2` · Option 1: one prompt does everything

**#35 [HIGH] [D+A]**
- Trích: "One-call baseline, three calculus papers: Haiku 4.5: 48 of 66 correct" rồi "One call mixes finding knowledge with writing. Separate retrieval?"
- Vì sao người nghe lạc: Con số xuất hiện không có task, đầu vào, người chấm; Haiku chưa giải thích. 48/66 không cho biết lỗi do tìm kiến thức hay do tính toán, nên không dẫn tới "tách retrieval".
- Cách sửa: Chuyển số này sang slide benchmark có mô tả thí nghiệm; ở đây chỉ lập luận về retrieval, hoặc đưa phân loại lỗi nếu có.

**#36 [MEDIUM] [D]**
- Trích: "writer input grew from about 8,600 to 30,700 tokens (one lab run)"
- Vì sao người nghe lạc: Không nói thêm bao nhiêu sample và chất lượng đổi ra sao; chỉ thấy tốn hơn.
- Cách sửa: Ghi số sample ở hai đầu và nói "quality not compared" nếu chưa so.


### Slide 42 · `pl_s3` · Option 2: retrieve broadly with flat search

**#37 [HIGH] [D+C]**
- Trích: "40 math question slots, simple search: covered 1 of 4 needed parts; returned material for every out-of-curriculum request"
- Vì sao người nghe lạc: "4 phần cần" là gì? "1 of 4" là trung bình trên 40 slot? Có bao nhiêu request ngoài chương trình? "simple search" là thuật toán nào? Slide 43–45 đều dựa vào đây.
- Cách sửa: Liệt kê 4 phần (chỉ dùng định nghĩa thật của nhóm), cách tính trung bình, số request ngoài chương trình, và một slot thật với đoạn trả về.


### Slide 43 · `pl_s4` · What repeats in exams and sources?

**#38 [LOW] [B]**
- Trích: "Build a topic pack per row."; "without the words “put back”, the answer 9/25 cannot be told from 3/10"
- Vì sao người nghe lạc: "topic pack" chưa định nghĩa; 9/25 và 3/10 xuất hiện trước khi khán giả thấy đề đủ.
- Cách sửa: Định nghĩa pack bằng danh sách thành phần; đưa đề Q1 lên trước.


### Slide 44 · `pl_s6` · Each question becomes one row

**#39 [LOW] [B]**
- Trích: "II.2 | ... Mixed · 1.0; shared stimulus: graph"; "Function monotonicity"; "no graph reading in (d)"
- Vì sao người nghe lạc: "stimulus", ký hiệu slot I.5/II.2 và yêu cầu ở (d) không giải thích. "One row per question makes the matrix checkable" cũng không nói kiểm cái gì.
- Cách sửa: Chú thích I = phần, 5 = câu; thay "stimulus" bằng "shared graph".


### Slide 45 · `pl_s8` · Does our retrieval step work?

**#40 [HIGH] [D+A]**
- Trích: "Queries with a hit: 1 of 31 → 31 of 31" / "Old search also scored 31 of 31 when given labels."
- Vì sao người nghe lạc: Dòng chú thích gần như phủ định dòng kết quả: hệ cũ đạt tối đa khi có nhãn, vậy khác biệt nằm ở nhãn hay ở search? "hit" nghĩa là gì, ai đánh giá liên quan, 31 query lấy đâu ra?
- Cách sửa: Nêu đúng điều thí nghiệm cho phép nói (khả năng tìm khi chỉ có topic), định nghĩa hit, nguồn query, hệ cũ và mới.

**#41 [HIGH] [D+A]**
- Trích: "Needed parts covered: 25% → 100%" / "40 math slots; more than one thing changed." và "Solver agreement: 11.67 → 12 of 12; +21,290 tokens per exam" / "Only 3 of 12 runs finished"
- Vì sao người nghe lạc: 100% có thể đúng theo định nghĩa nếu pack được dựng để chứa đúng 4 phần đó. "11.67" là trung bình của mấy lần nào? 3/12 run hoàn tất thì không kết luận được; vì sao 9 run kia hỏng? Solver agreement không phải độ đúng. "Retrieval is better" chỉ đỡ được ở nghĩa "coverage".
- Cách sửa: Đổi kết luận thành "coverage increased on 40 slots; quality effect unknown". Bỏ dòng 3 hoặc ghi lý do run không xong. Nói ai định nghĩa 4 phần và ai chấm coverage.


### Slide 46 · `pl_s10` · What happens when Composer gets more?

**#42 [MEDIUM] [D]**
- Trích: "Composer usually follows samples more closely when given more instructions." / "Observed during development; not counted."
- Vì sao người nghe lạc: Một quan hệ nhân quả ngược trực giác, gắn "Pattern (observed)" nhưng không đếm; cả thiết kế mutation dựa trên nó.
- Cách sửa: Cho một cặp output thật (trước/sau khi thêm chỉ dẫn), hoặc ghi "anecdotal".

**#43 [MEDIUM] [B+A]**
- Trích: "Quality rules and variety pull apart."; "Composer, the writer"
- Vì sao người nghe lạc: Chữ "quality rules" chưa xuất hiện trong bảng. Composer được gọi là writer ở đây nhưng vai trò mãi tới slide 63 mới định nghĩa (ngoài danh sách tên ở slide 20).
- Cách sửa: Viết kết luận bằng đúng từ của bảng: "tighter instructions → more copying".


### Slide 47 · `pl_s11` · Split the diversity problem in two

**#44 [MEDIUM] [B+D]**
- Trích: "→ mutation" / "→ augmentation"; "Rejected: more tokens, needs much data, and may still repeat."
- Vì sao người nghe lạc: Hai thuật ngữ mượn không giải thích. "mutation" còn được dùng với nghĩa khác (ghi/sửa dữ liệu) ở slide 80. Phương án 30 sample bị loại không qua thử.
- Cách sửa: Gọi là "choose a variation" và "create new variations"; ghi "rejected by reasoning, not tested".


### Slide 48 · `pl_s13` · A question is three choices

**#45 [HIGH] [A+C]**
- Trích: "A question is three choices" Reasoning / Setting / Rule; ví dụ "factory, multiplication" và "laboratory, complement"
- Vì sao người nghe lạc: Mỗi ví dụ chỉ có 2 nhãn, không biết nhãn nào là Reasoning, nhãn nào là Rule. Câu "Teachers also draw on experience" không dẫn tới mô hình 3 thành phần. Q1-B (ít nhất một, 16/25) có thể đã đổi độ khó/mục tiêu, trong khi slide nói level bị khóa mà không cho thấy cách kiểm.
- Cách sửa: (minh họa) Bảng 3 cột cho Q1-A và Q1-B, điền đủ Reasoning, Setting, Rule; thêm một câu về cách xác nhận cùng level.


### Slide 49 · `pl_s14` · Small lists make many briefs

**#46 [HIGH] [A+D]**
- Trích: "30 sample papers = at most 30 questions"; "One more sample adds only 1."
- Vì sao người nghe lạc: Một đề (paper) có nhiều câu; deck dùng đề 22 câu. Phép so sánh đang so 60 tổ hợp với một con số sai đơn vị. Slide 47 nói "30 samples for 10 questions".
- Cách sửa: Đổi thành "30 sample questions" nếu đó là ý đúng; nói rõ brief không phải là câu hỏi và chưa chắc hợp lệ.


### Slide 50 · `pl_s15` · The planner assigns one brief per row

**#47 [HIGH] [A+B+D]**
- Trích: "Offline check, earlier effort: 128 draws used all 64 cards (57 without history)."
- Vì sao người nghe lạc: Slide trước nói 60 brief, ở đây 64 "cards"; không biết card có phải brief, 57 là card gì được dùng, "earlier effort" là hệ nào. Không đo được đa dạng của câu hỏi.
- Cách sửa: Dùng một từ (brief); ghi rõ danh sách tạo 64 là thử nghiệm khác, "57 of 64 cards used without history", hoặc bỏ dòng này.


### Slide 51 · `pl_s16` · Pattern: how questions are made from other questions

**#48 [MEDIUM] [D]**
- Trích: "Teachers usually reverse a question"; "Teachers often keep a question’s structure but change its setting"
- Vì sao người nghe lạc: Không có nguồn quan sát.
- Cách sửa: Dẫn nguồn hoặc ghi "assumption".


### Slide 52 · `pl_s17` · Split augmentation into one job per step

**#49 [HIGH] [A]**
- Trích: "Pool: keeps only accepted ones." / "Pool of briefs" / "New candidate"
- Vì sao người nghe lạc: Brief là bộ ba (reasoning, setting, rule) theo slide 48, còn ở đây thứ được sinh và kiểm là một câu hỏi mới. Mục B lẽ ra bổ sung mục cho danh sách. Không biết câu đảo ngược đi vào danh sách nào.
- Cách sửa: Chọn một: augmentation sinh câu mẫu hay sinh entry mới cho 3 danh sách; vẽ mũi tên từ câu mới tới entry được rút ra.


### Slide 53 · `pl_s18` · Augment: hide one quantity, then check

**#50 [MEDIUM] [A+B]**
- Trích: "4 A person reviews" so với "The AI drafts; the checks decide."; "Check: r/(r+2) = 3/5, so r = 3."
- Vì sao người nghe lạc: Nếu người phải duyệt từng câu thì không phải "checks decide". Bước từ 9/25 sang 3/5 bị bỏ. "Not a near copy" kiểm thế nào khi câu đảo chỉ đổi ẩn số?
- Cách sửa: Ghi ai quyết định cuối; thêm "(r/(r+2))² = 9/25 → r/(r+2) = 3/5"; nêu tiêu chí near-copy.


### Slide 54 · `pl_s19` · What is shown, and what is not

**#51 [MEDIUM] [B+D]**
- Trích: "Related work (abstracts only)"; "Q1-inv"; "Packs: coverage 25% → 100% (40 math slots)."
- Vì sao người nghe lạc: "abstracts only" khiến người nghe tưởng nhóm không đọc bài; tên ba công trình không giải thích và không có trích dẫn. Mục "We know" bỏ mất caveat của slide 45 (hệ cũ 31/31 khi có nhãn; nhiều thứ cùng đổi).
- Cách sửa: Giữ caveat trong "We know"; ghi trích dẫn đầy đủ và một câu liên quan, hoặc bỏ cột.


### Slide 55 · `h7c0ebb8ea1bded7d_22_384` · BENCHMARKS

**#52 [MEDIUM] [A]**
- Trích: "BENCHMARKS — Testing our assumptions:" (thân trống)
- Vì sao người nghe lạc: Slide báo benchmark nhưng tiếp theo là lập luận thiết kế; benchmark thật bắt đầu ở 58 rồi bị xen kẽ. Không nói đang kiểm giả định nào.
- Cách sửa: Chuyển xuống ngay trước khối benchmark và liệt kê giả định kèm slide kiểm tra, hoặc xóa.


### Slide 56 · `pp_s01` · Component 3 turns the plan into a checked exam

**#53 [MEDIUM] [A]**
- Trích: "Goal: show that each question has one clear correct answer before a teacher sees it."
- Vì sao người nghe lạc: AI solver đồng ý không "chứng minh" được câu có một đáp án đúng; slide 68 chỉ nói "likely correct", slide 76 còn một câu sai không bị cờ.
- Cách sửa: Đổi thành "check ... and flag doubtful ones".


### Slide 57 · `pp_s02` · Split the component: planner, then pipeline

**#54 [MEDIUM] [A]**
- Trích: "Split the component: planner, then pipeline" / "PLANNER AND RETRIEVAL Component 2"
- Vì sao người nghe lạc: Nói đang tách component 3, nhưng một nửa lại là component 2. Tên component 2 cũng đổi giữa các slide (Knowledge retrieval / retrieval and planning, diversity).
- Cách sửa: Bỏ slide, hoặc đổi thành "From Component 2 to Component 3"; thống nhất tên.


### Slide 58 · `h7c0ebb8ea1bded7d_21_91` · First, agree on what makes an exam usable

**#55 [HIGH] [A]**
- Trích: "why Haiku 5.5 beats Opus 5.5"; "Too many false alarms (18–19 items)"; "ending Baseline's 0% silent errors"
- Vì sao người nghe lạc: Slide đặt luật chấm đã chứa kết quả (ai thắng, số false alarm của thí nghiệm chưa kể). Người nghe sẽ nghĩ tiêu chí viết sau khi biết kết quả. "Baseline's 0% silent errors" đọc ngược nghĩa (tức baseline không có lỗi im lặng).
- Cách sửa: Xóa mọi kết quả khỏi slide luật; viết "Baseline flags 0% of its errors". Nói tiêu chí được chốt trước hay sau khi chạy, đúng sự thật.

**#56 [HIGH] [B+D]**
- Trích: "Tier 0 · Hard Gate", "Never Break Good Items (0 Reg.)", "False Alarms (FP)", "Answer Key Accuracy Target ≥ 95%"
- Vì sao người nghe lạc: 7 dòng × 5 cột chữ nhỏ; regression, FP, flagged chưa định nghĩa. 95% từ đâu? "Accuracy" đo key hay câu hỏi, đơn vị là câu hay ý đúng/sai?
- Cách sửa: Giữ 4 bậc, mỗi bậc một câu thường; định nghĩa correct, flagged, false alarm bằng một câu Q1 (minh họa); ghi lý do chọn 95%.


### Slide 59 · `pp_s03` · Option 1: one model, one call

**#57 [HIGH] [A+D]**
- Trích: "three calculus papers, 22 questions each" (slide 60: "full 22-question THPT Math exam"); "usually got about one question in four wrong"; "A single large prompt often mixes format rules with too much material."
- Vì sao người nghe lạc: Cùng 48/66, 50/66 lúc là đề giải tích, lúc là đề THPT Toán đầy đủ. "Usually" từ 3 đề/model. Dòng 2 viết "often" nhưng tự ghi "not measured", lại nằm trong bảng Pattern.
- Cách sửa: Thống nhất mô tả bộ đề; nói thẳng "in this test: 18/66 and 16/66 wrong"; chuyển dòng 2 thành "assumption" ngoài bảng.


### Slide 60 · `h7c0ebb8ea1bded7d_21_96` · One AI in one shot is fast—but misses errors silently

**#58 [HIGH] [D]**
- Trích: "Correct / 66", "Accuracy" (toàn bộ benchmark 60–77)
- Vì sao người nghe lạc: Không slide nào nói đáp án chuẩn từ đâu, ai chấm (người, model, script), chấm đáp án hay cả chất lượng câu, đơn vị khi phần đúng/sai có nhiều ý, 3 đề dùng prompt/ma trận nào, mỗi đề có phải do chính cấu hình đó viết (mỗi cấu hình giải một bộ câu khác nhau). ± cũng không định nghĩa.
- Cách sửa: Thêm slide thiết lập thí nghiệm trước 58: task, input, model, số lần, người chấm, quy tắc đúng, ± là gì, 66 câu có giống nhau giữa các cấu hình không.

**#59 [HIGH] [D+A]**
- Trích: "A Bigger Model Didn't Solve It"; "81.8% ... 4 (n=1)"; "4 to 18 wrong questions"
- Vì sao người nghe lạc: Opus chỉ có 1 đề qua format; so 18/22 của 1 đề với 66 câu của Haiku là không cân, và 81.8% vẫn là số cao nhất bảng. "4 to 18 wrong" trộn mẫu số 22 và 66. "contradicts its own written solution on 3 of 4" không có ví dụ.
- Cách sửa: Ghi "Opus: not comparable (n=1)"; báo lỗi theo tỉ lệ; cho một trong 3 câu tự mâu thuẫn.

**#60 [MEDIUM] [B+C]**
- Trích: "rep-2 failed P2 objective IDs"; "(P1-10, P2-3c, P3-1, P3-5)"; "Haiku 4.5", "Opus 5.5 medium"
- Vì sao người nghe lạc: Mã nội bộ. Không nói Haiku/Opus là model nào, của ai, "medium" là gì. Không có ví dụ câu sai.
- Cách sửa: Xóa mã; thêm một dòng giới thiệu model; đưa một câu sai thật.


### Slide 61 · `pp_s04` · Option 2: keep saying “make it better”

**#61 [HIGH] [A]**
- Trích: "Option 2: keep saying “make it better”" nhưng bằng chứng là "Our first extra-check loop ... fell from 58 to 52"
- Vì sao người nghe lạc: Vòng lặp được đo (v1) không phải "bảo model làm tốt hơn": theo slide 74 nó chạy lại trên các chỗ lệch với Solver, tức có phản hồi bên ngoài. Nó chỉ tồn tại sau khi có pipeline chưa được giới thiệu. Dòng 1 (đúng với Option 2) thì "not run".
- Cách sửa: Option 2: ghi "not tested; Self-Refine reports gains with structured feedback". Chuyển số 58→52 xuống sau khi giới thiệu Reviewer (slide 74).

**#62 [MEDIUM] [D]**
- Trích: "usually turned some correct questions wrong"; "all four model and schedule pairs lost 4 to 12"
- Vì sao người nghe lạc: "schedule pairs", "setup", "loop" chưa hiểu được; số ròng không cho biết bao nhiêu câu đúng bị làm hỏng.
- Cách sửa: Gọi là net change; nếu có dữ liệu từng câu thì báo broken và fixed riêng.


### Slide 62 · `pp_s05` · Pattern: a real exam is made by a committee

**#63 [MEDIUM] [D]**
- Trích: "Documented for formal exam boards (Cambridge, OCR)"; "Only a fresh solver notices missing conditions."
- Vì sao người nghe lạc: Không có trích dẫn cụ thể; "Only" là tuyệt đối. Cũng không có vai Illustrator trong quy trình hội đồng dù bốn vai được suy ra từ đây.
- Cách sửa: Ghi tên tài liệu; đổi "Only" thành "A fresh solver is more likely to"; nói Illustrator đến từ nhu cầu riêng.


### Slide 63 · `pp_s06` · Composer: writes the questions and a proposed key

**#64 [LOW] [C+A]**
- Trích: "Constructed: “Solve x² = 9”. A: 3, B: −3. Key A assumes x > 0"
- Vì sao người nghe lạc: Chỉ có 2 lựa chọn trong khi slide 28 quy định 1 đúng + 3 sai. Ví dụ này lại khác Q1.
- Cách sửa: Ghi đủ 4 lựa chọn (minh họa) hoặc nói đây là câu rút gọn; cân nhắc dùng Q1 thiếu chữ "put back".


### Slide 65 · `pp_s08` · Illustrator: turns a drawing request into figure code

**#65 [LOW] [A]**
- Trích: "for “where do y = x² and y = 9 meet?” it draws both curves before the solve"; "Draw first"
- Vì sao người nghe lạc: Hình vẽ cả hai đường có thể lộ giao điểm, tức lộ đáp án. "checked against the request" không nói ai kiểm.
- Cách sửa: Chọn ví dụ hình không lộ đáp án; ghi cách kiểm hình.


### Slide 66 · `pp_s09` · Reviewer: decides whose fault a disagreement is

**#66 [MEDIUM] [B+A]**
- Trích: "REVIEWER compares both attempts and routes the issue"; "Unlike the Solver, it sees the key."
- Vì sao người nghe lạc: Không nói Reviewer là model hay luật; nếu là model thì ai bắt lỗi Reviewer? Slide 75–76 sau đó nói chẩn đoán do "strict exact-fraction math check".
- Cách sửa: Ghi Reviewer gồm gì (LLM, script số học, hay cả hai) và loại câu nào script không kiểm được.


### Slide 67 · `pp_s10` · What makes Composer and Solver different?

**#67 [HIGH] [A+D]**
- Trích: Bảng 4 ô đều "Not measured"; "We keep what each role sees and is told: it decides which errors it can catch." / "We ignore the model brand: our design does not depend on it."
- Vì sao người nghe lạc: Khẳng định "thông tin nhìn thấy quyết định lỗi bắt được" không được đo, nhưng slide 69–70 trình bày như đã chứng minh. "Bỏ qua model" trái với kết luận chọn model ở slide 77. Bảng toàn ô trống không giúp gì.
- Cách sửa: Ghi là giả thuyết; thay bảng bằng sơ đồ ai thấy gì. Nói rõ benchmark so one-call với pipeline, không cô lập tác động của blind.


### Slide 68 · `pp_s11` · Why a batch needs a solver

**#68 [HIGH] [A]**
- Trích: "Team estimate, not measured: about 3 of 30 questions may be flawed"
- Vì sao người nghe lạc: Slide 59–60 vừa đo 16–18/66 sai (khoảng 1/4). Ước lượng 1/10 không đo được đặt cạnh số đo, không biết tin số nào.
- Cách sửa: Bỏ ước lượng; dùng số baseline đã đo của slide 60 kèm phạm vi (3 đề Toán).

**#69 [HIGH] [A]**
- Trích: "Still disagree after 2 rounds: hand to a human" (slide 76: "smart 1-pass repair loop", "Loop = 1")
- Vì sao người nghe lạc: Thiết kế và cấu hình được đo/được chọn không cùng số vòng; không biết hệ giao cho giáo viên là cái nào.
- Cách sửa: Thống nhất, hoặc ghi "design: up to 2 rounds; benchmark: 1".

**#70 [MEDIUM] [A+B]**
- Trích: "Why a batch needs a solver"; "Why this order: only a disagreement needs the Reviewer."; "Agree: likely correct"
- Vì sao người nghe lạc: Tiêu đề hỏi vì sao cần solver nhưng slide là lưu đồ. "batch" chưa định nghĩa. Cả hai cùng sai thì không ai thấy, rủi ro này không được nói.
- Cách sửa: Đổi tiêu đề "Check flow"; thêm "agreement can still be wrong" và dẫn ví dụ câu sai không bị cờ ở slide 76.


### Slide 69 · `h7c0ebb8ea1bded7d_21_101` · Splitting roles fixes format and catches 85%–92% of mistakes

**#71 [HIGH] [A+D]**
- Trích: "Splitting roles fixes format and catches 85%–92% of mistakes"; "Accuracy climbs +7.6% to +12.1%" cùng "Accuracy is still 80%–88% because flagged mistakes aren't fixed yet."
- Vì sao người nghe lạc: Loop = 0 thì không câu nào được sửa, vậy câu đúng thêm đến từ đâu (viết từng phần, prompt khác, nhiều token hơn, hay nhiễu)? Opus giảm 81.8% → 80.3% nhưng bị bỏ khỏi câu "climbs". Đơn vị đúng là điểm phần trăm. Pipeline đổi nhiều thứ cùng lúc, token gấp khoảng 5–7 lần với Haiku, nên không quy được cho "splitting roles". Format 100% với Haiku vốn đã 100%.
- Cách sửa: Tiêu đề: "The pipeline flagged 85–92% of wrong items (3 papers per setup)". Nêu mọi thứ khác baseline; giải thích hoặc thừa nhận chưa biết vì sao accuracy đổi; ghi Opus giảm.

**#72 [MEDIUM] [D+A]**
- Trích: "Working section-by-section more than doubles wait time"; "False Alarms 2 ... 9 ... 4"
- Vì sao người nghe lạc: Opus 83.7s → 137.9s chỉ khoảng 1.65 lần. False alarm không được bình luận; thiếu mẫu số (số câu đúng bị cờ), nên không biết 9 là nhiều hay ít. Không nói tỉ lệ cờ trên tổng câu.
- Cách sửa: Giới hạn câu "doubles" cho Haiku; báo flagged đúng / tổng số cờ.

**#73 [HIGH] [B]**
- Trích: Bảng 6 hàng × 10 cột; "A 4-agent team", "Sequence (L0)", "Loop = 0", "Mean Tokens 66,099 ± 1,183"
- Vì sao người nghe lạc: Không đọc kịp khi chiếu; ký hiệu chưa giải thích; benchmark này không nhắc Illustrator/Draw nên không rõ "4-agent" gồm ai (slide 72 chỉ vẽ Composer, Blind Solver, Reviewer).
- Cách sửa: Giữ 4 cột: setup, correct, wrong flagged, time. Giải thích L0; nói Illustrator có chạy trong đề này không.


### Slide 70 · `h7c0ebb8ea1bded7d_21_106` · One writer misses its own slip—a blind solver catches it

**#74 [HIGH] [A]**
- Trích: "Draw 2 (no replacement). P(both red)?"; "Forgets 1st ball isn't put back → writes 3/5 × 3/5 = 0.36"
- Vì sao người nghe lạc: Từ slide 40–54, Q1 là bài CÓ hoàn lại, đáp án đúng 9/25 (= 0.36). Ở đây cùng 3 đỏ 2 xanh nhưng không hoàn lại, 0.36 thành lỗi. Người nghe sẽ tưởng nhóm sai đáp án. Slide này cũng đổi sang số thập phân.
- Cách sửa: Dùng ví dụ khác số bi, hoặc nói to "same box, different rule" và giữ phân số.

**#75 [HIGH] [D+A]**
- Trích: "Mismatch caught instantly! (84.6%–92.3%)"; "0% caught — all 16–18 Haiku errors & 4 Opus errors slip out unflagged."; "it nods along and misses the flaw"
- Vì sao người nghe lạc: Ví dụ bịa (chú thích nhỏ "Illustrative") bị gắn tỉ lệ đo thật. Baseline không có bước kiểm nên 0% là đúng theo định nghĩa, không phải phát hiện. "Tự kiểm bản nháp thì gật đầu" không hề được thử: baseline "no independent checker" không phải self-check. Hai lời giải khác nhau không đảm bảo biết ai sai. Giả định Composer sai còn Solver đúng.
- Cách sửa: Tách ví dụ và số; ghi "baseline has no checker"; nếu muốn so blind với self-check thì phải chạy, nếu chưa thì ghi là giả thuyết. Xóa "Real Benchmark 0%".


### Slide 71 · `pp_s12` · Algorithm: Input, Compose, Draw, Solve, Review

**#76 [HIGH] [A]**
- Trích: "Overlapped: section B starts Input while A is composing" (slide 72: "All 3 sections draft together", một Review chung)
- Vì sao người nghe lạc: Hai thuật toán song song khác nhau: pipeline so le, mỗi phần có Review riêng; slide 72 bắt đầu cùng lúc 0s, Review gom ở cuối. Không biết cái nào được đo. So sánh với CPU pipeline càng gây lẫn.
- Cách sửa: Chỉ giữ sơ đồ đúng với cách benchmark đã chạy.


### Slide 72 · `h7c0ebb8ea1bded7d_21_143` · Why parallel execution cuts waiting time nearly in half

**#77 [HIGH] [D+A]**
- Trích: "Why parallel execution cuts waiting time nearly in half"; "Same 4 agents · Same token count"; "Illustrative timeline scaled to ... 193.1s ... 114.4s"
- Vì sao người nghe lạc: Độ dài từng khối là minh họa nên không giải thích được "why". Chỉ có 3 loại khối, không có Illustrator dù nói 4 agents. "Same token count" chỉ xấp xỉ (70,540 và 69,444). "Nearly in half" cho mức 39–45%. Cùng nội dung với 71 và 73.
- Cách sửa: Gộp 71–73; ghi "illustrative block lengths" ngay cạnh hình; tiêu đề "about 40% less wait".


### Slide 73 · `h7c0ebb8ea1bded7d_21_111` · Running 3 exam sections in parallel cuts wait time by ~40%

**#78 [HIGH] [A+D]**
- Trích: "Big Win · 39%–45% Faster Across All 3 Models"; Haiku 5.5: 58/66 → 54/66; Haiku 4.5 FP 2 → 9
- Vì sao người nghe lạc: Song song làm mất 4 câu đúng ở Haiku 5.5 (87.9% → 81.8%) và Haiku 4.5 tăng false alarm 2 → 9, không được nói. Nếu chạy song song không đổi nội dung thì dao động này là nhiễu; khi đó mọi chênh lệch vài câu trong deck (kể cả +2 ở slide 76) không có ý nghĩa với 3 đề.
- Cách sửa: Nói thẳng mức dao động giữa các lần chạy và dùng nó làm cảnh báo cho các so sánh sau.

**#79 [MEDIUM] [B]**
- Trích: "53/66 (fixed)"; "Opus 5.5 med (Suite A · post-Comp.)"; "FP"
- Vì sao người nghe lạc: "fixed", "post-Comp.", "Suite A" không bao giờ được định nghĩa. Có vẻ Opus dùng lại cùng bản nháp, nhưng người nghe phải đoán, và nếu vậy Opus không được so cùng cách với Haiku.
- Cách sửa: Viết rõ "same Composer drafts reused; only checking was re-run" nếu đúng.


### Slide 74 · `h7c0ebb8ea1bded7d_21_121` · A blind repair loop backfired—breaking 4 to 12 good items

**#80 [HIGH] [A+D]**
- Trích: "False alarms surged to 18–19 (Haiku)"; "breaking 4 to 12 good items"; "Never Break Good Items"
- Vì sao người nghe lạc: Bảng cho Haiku 4.5 Parallel false alarm 9 → 8, tức không phải mọi setup Haiku đều lên 18–19. "-4 đến -12" là thay đổi ròng của số câu đúng, không phải số câu đúng bị làm hỏng. Hàng Opus Seq+L1 có mẫu số khác (39/44) và các dấu sao.
- Cách sửa: Sửa thành "up to 19 (3 of 4 Haiku setups reached 18–19)"; tiêu đề "net loss of 4–12 correct items"; bỏ hàng Opus khỏi bảng chính.

**#81 [MEDIUM] [A+B]**
- Trích: "Loop v1 ran a second pass on mismatches without checking whether the Writer or Solver made the mistake"; "Alert-only (D2 timeout)"
- Vì sao người nghe lạc: Slide 66 giới thiệu Reviewer làm đúng việc xác định lỗi, slide 68 vẽ nó trong luồng. Vậy v1 không có Reviewer? "Alert-only", "D2" chưa giải thích. Không có ví dụ một câu đúng bị v1 làm hỏng.
- Cách sửa: Nói v1 khác thiết kế slide 68 ở đâu; thêm một câu thật bị hỏng.


### Slide 75 · `h7c0ebb8ea1bded7d_21_138` · Loop v1 vs. Loop v2: blind rewrite vs. smart repair

**#82 [HIGH] [A+D]**
- Trích: "v2 Outcome: +12 items fixed · 0 Regressions · 0 False Alarms"; "Writer = 0.30 vs Solver = 0.25 ... 18 other questions are already clean"
- Vì sao người nghe lạc: Đưa kết quả trước bảng bằng chứng và gắn vào một ví dụ giả. "0 False Alarms" sai với slide 76: Sequence+v2 còn "2 (-2)". "+12" là +10 (Sequence) cộng +2 (Parallel), hai bộ đề chạy riêng.
- Cách sửa: Bỏ dòng outcome khỏi slide cơ chế; ở slide kết quả báo từng cấu hình.

**#83 [HIGH] [B+D]**
- Trích: "Strict exact-fraction math check pinpoints whether Writer or Solver erred."; "Agreed items are strictly locked → 0 broken good items"
- Vì sao người nghe lạc: Đây là mấu chốt của v2 mà không giải thích: ai tính phân số chuẩn, chương trình hay model? Làm được với câu không ra phân số, đúng/sai, hay môn khác Toán không? Nếu nó biết đáp án đúng, và cũng là bộ chấm accuracy, thì 98.5% là tự chấm. "0 hỏng" là hệ quả của khóa, nhưng khóa cũng giữ nguyên câu sai mà hai bên cùng đồng ý.
- Cách sửa: Một slide: đầu vào, cách tính, loại câu áp dụng, độc lập với bộ chấm hay không; nói giới hạn của khóa.


### Slide 76 · `h7c0ebb8ea1bded7d_21_126` · Checking who erred first (v2) hits 98.5% with 0 regressions

**#84 [HIGH] [D+A]**
- Trích: "Checking who erred first (v2) hits 98.5% with 0 regressions"; "Setup (Haiku 5.5 · v2 Suite B)"
- Vì sao người nghe lạc: "Suite B" không định nghĩa. Chưa có vòng sửa mà Parallel L0 đã 63/66 (95.5%, đạt mục tiêu), trong khi cùng tên cấu hình ở Suite A là 54/66; Sequence L0 là 55 so với 58. Token L0 tăng từ khoảng 70k lên 126k–139k. Vậy phần lớn bước nhảy so với slide 73 đến từ thay đổi suite (gồm "strict exact math checks"), không phải vòng sửa. Ở cấu hình được chọn v2 chỉ +2/66. Seq+v2 cũng đạt 65/66.
- Cách sửa: Bảng ablation cùng suite, cùng bản nháp: pipeline cũ → thêm exact check → thêm loop. Tiêu đề trung thực: "In Suite B, one repair pass fixed 10 (sequential) and 2 (parallel) items". Liệt kê mọi khác biệt A/B.

**#85 [HIGH] [A]**
- Trích: "Flagged 0/1" (cả hai hàng v2); "Breakthrough: ... +12 wrong items (+10 Seq, +2 Par) ... 98.5% (65/66) and 0 false alarms."
- Vì sao người nghe lạc: Câu sai còn lại không bị gắn cờ, tức lọt tới giáo viên im lặng, đúng lỗi slide 60 lên án và trượt tiêu chí #4. Parallel L0 cũng chỉ cờ 2/3 (66.7%), thấp hơn Suite A. Cộng +10 và +2 rồi ghép với 65/66 và 0 FA khiến người nghe tưởng một hệ sửa 12 câu.
- Cách sửa: Đưa "the one remaining error was not flagged" lên tiêu đề phụ; bỏ phép cộng; cho xem câu bị lọt.

**#86 [MEDIUM] [D+B]**
- Trích: "single-shot Haiku 5.5 Baseline passed only 1/3 seeds (seed 101: 17/22)—proving that strict verification requires the multi-agent pipeline"; "≥ 126,372"
- Vì sao người nghe lạc: Baseline trượt format không "chứng minh" rằng cần pipeline nhiều agent. "seeds" và dấu ≥ không giải thích.
- Cách sửa: Xóa chữ "proving"; chú thích vì sao token chỉ là chặn dưới.


### Slide 77 · `h7c0ebb8ea1bded7d_21_131` · Haiku 5.5 Parallel + Targeted Loop (v2) wins all 4 tiers

**#87 [HIGH] [A+D]**
- Trích: "Why Not Opus 5.5 (medium)?" ... "~33–52% more tokens and ~11–39% slower across Parts 1–5"; "detection edge (12/13 vs. 13/13)"
- Vì sao người nghe lạc: Trong các bảng, Opus NHANH hơn Haiku 5.5 ở mọi hàng (83.7/93.3s; 137.9/193.1s; 84.1/114.4s; 168.0/237.9s; 129.6/149.8s), và nhanh hơn Haiku 4.5 trừ baseline. Có vẻ chiều so sánh bị đảo. Token L0 của Opus so với Haiku 5.5 chỉ lệch −3% và +0.7% (baseline thì gấp khoảng 3 lần); tôi không dựng lại được khoảng 33–52% từ bảng nào. "13/13" không xuất hiện trước đó. Đây là lỗi dễ bị bắt nhất.
- Cách sửa: Tính lại từ log, ghi công thức; nếu Opus nhanh hơn thì nói vậy và nêu lý do chọn thật (chỉ khi có số tiền).

**#88 [HIGH] [A+D]**
- Trích: "wins all 4 tiers"; "outperform a bigger, more expensive model"
- Vì sao người nghe lạc: Opus không chạy v2/Suite B nên không có so sánh cùng điều kiện. Tier 2 gồm phát hiện lỗi (#4) nhưng hàng thắng cờ 0/1, slide chỉ nêu FP. Tier 3: 186.2s chậm hơn nhiều hàng khác (Parallel L0 Suite B 148.4s; Opus Par+L1 129.6s) và chỉ nhanh hơn Seq+v2 của chính nó. "Tier 0 3/3" thì nhiều cấu hình đạt. Kết luận chỉ từ 3 đề Toán, trong khi phạm vi là 7 môn và V-ACT.
- Cách sửa: Đổi thành "We pick Haiku 5.5 Parallel + v2: 65/66 on 3 Math papers; its one error was not flagged; Opus not tested with v2". Ghi giới hạn môn và cỡ mẫu.

**#89 [HIGH] [D]**
- Trích: "at Haiku pricing"; "low cost"; "lower operating cost"; "Every exam usable"
- Vì sao người nghe lạc: Không có đơn giá hay chi phí mỗi đề. Cấu hình thắng dùng 161,344 token, hơn gấp đôi các hàng L0 Suite A và khoảng 16 lần baseline Haiku 5.5 (9,792). "Every exam usable" suy từ kiểm format/PDF của 3 đề.
- Cách sửa: Cho chi phí/đề tính từ token và đơn giá có nguồn, hoặc xóa mọi từ về giá; "usable" → "passed format and PDF check (3/3)".


### Slide 78 · `h7c0ebb8ea1bded7d_81_0` · Designing ASTRA’s Chatbot Agent

**#90 [HIGH] [A]**
- Trích: "CHATBOT AGENT / PROBLEM DEFINITION & SCOPE — ASTRA already supports exam creation, editing and review."
- Vì sao người nghe lạc: Nhảy từ benchmark sang một bài toán mới. Component 4 (Review and export) chưa từng được trình bày; không nói đây là component 5; "Workspace" biến mất. Phần này dùng khung "Decision 01–04", số trang quay về 01.
- Cách sửa: Thêm slide Component 4 (giáo viên thấy cờ thế nào, sửa, duyệt, xuất) và slide chuyển "Component 5"; dùng lại thanh định vị 5 ô.

**#91 [MEDIUM] [B]**
- Trích: "UI / Backend / MAS as needed"; "Chat inference cost"
- Vì sao người nghe lạc: MAS chưa bao giờ được giải thích; "Chat inference" là thuật ngữ nội bộ.
- Cách sửa: Viết "multi-agent exam pipeline (Component 3)" và "cost of the chatbot’s AI calls".


### Slide 79 · `h7c0ebb8ea1bded7d_81_32` · Why make the chatbot rediscover the UI?

**#92 [MEDIUM] [D+C]**
- Trích: "The first prototype ... was slow and difficult to control."
- Vì sao người nghe lạc: Không có số hay ví dụ một lần mất kiểm soát. "Instruction Library" không có ví dụ một mục.
- Cách sửa: (minh họa) Một entry: open_answer_key(exam_id) và điều kiện; một lỗi thật của prototype.


### Slide 80 · `h7c0ebb8ea1bded7d_81_62` · A supported action can still be the wrong action

**#93 [LOW] [B]**
- Trích: "Utterance → goal + target + constraints → grounded workflow → verified effect"; "prevent mutation"; nguồn "FrameV3"
- Vì sao người nghe lạc: "grounded", "mutation", "FrameV3" không hiểu được; mutation ở slide 47 nghĩa khác.
- Cách sửa: Chạy một câu cụ thể qua từng ô; "prevent mutation" → "block any edit"; bỏ FrameV3.


### Slide 81 · `h7c0ebb8ea1bded7d_81_116` · Turn recurring situations into decision rules

**#94 [HIGH] [D]**
- Trích: "Evidence: 6/40 → 19/40 correct local resolutions on a matched offline router replay."
- Vì sao người nghe lạc: Không biết 40 câu lấy từ đâu, "router" và "replay" là gì, mốc 6 là bản nào, ai chấm đúng, 21 câu còn lại là chuyển LLM an toàn hay giải sai (điều quan trọng nhất), và các luật P1–P5 có được viết dựa trên chính 40 câu này không (slide 85 đòi held-out).
- Cách sửa: Báo 3 số: đúng / chuyển LLM / sai; nguồn câu; có held-out hay không; tên hai bản được so.


### Slide 82 · `h7c0ebb8ea1bded7d_81_164` · Choose the least computation that is sufficient

**#95 [MEDIUM] [B+C]**
- Trích: "converge on the same semantic contract and trusted execution path"; "check its receipt. Continue only while the next step is determinate."; "An unresolved local request is not a local failure if it defers safely."
- Vì sao người nghe lạc: Câu chữ rất trừu tượng; "Local" chưa được định nghĩa là "bằng luật, không gọi LLM". Không có ví dụ chạy 5 bước.
- Cách sửa: (minh họa) Chạy "Show the answer to Q3" qua 5 bước; thay từ bằng "result confirmation".


### Slide 83 · `h7c0ebb8ea1bded7d_81_235` · The same outcome can require zero Chat calls

**#96 [MEDIUM] [D+B]**
- Trích: "9,816 ms · 1 Chat call" so với "72 ms · 0 Chat calls"; "S01"; "checked answer-view state"
- Vì sao người nghe lạc: Một trường hợp, UI và ngữ cảnh khác nhau (slide tự ghi). Hai ảnh chụp không đọc được và không thấy cùng một trạng thái. Câu tiếng Việt không dịch.
- Cách sửa: Bỏ hoặc chuyển phụ lục; nếu giữ, cắt phóng to vùng đáp án và dịch "Open the answer table".


### Slide 84 · `h7c0ebb8ea1bded7d_81_253` · Accuracy first. Selective inference second.

**#97 [HIGH] [A]**
- Trích: "+ Structured intent (LLM-first) 34/38 (89.5%)" so với "+ Local routing (hybrid) 30/38 (78.9%)"; "Decision: retain structured intent; improve fallback before expanding local coverage."
- Vì sao người nghe lạc: Tiêu đề "Accuracy first" nhưng slide 82, 83, 85 giới thiệu/giữ hybrid ("Current semantic hybrid", "Keep verified local paths"), cấu hình mất 4 câu để bớt 6–7 lượt gọi, trung vị chỉ nhanh hơn 5.133 → 5.016s. Người nghe không biết bản nào được phát hành.
- Cách sửa: Một câu rõ: bản đang chạy là gì, vì sao, và 4 lỗi thêm của hybrid do đâu.

**#98 [HIGH] [D]**
- Trích: "38 matched objectives per configuration"; "Task success"; "4.531 s → 0.063 s 7/7 passed on both paths"; "Two timeout cases excluded from every column."; "Local subgroup selected after execution"
- Vì sao người nghe lạc: Không biết objective là gì (ví dụ), từ đâu, ai chấm success, chạy mấy lần; loại 2 case timeout (bởi cấu hình nào?) có thể làm lệch; nhóm 7 chọn sau khi chạy nên 7/7 đạt là do cách chọn, không nên in thành số lớn. 39 → 32 là bớt 7 lượt gọi còn nhóm con ghi 6 → 0, không giải thích. "quota-based" cost, "Haiku gateway alias", "E4 conditioned cohorts" không hiểu được.
- Cách sửa: Cho 2 objective mẫu, luật chấm, báo cả 40 với timeout là fail (hoặc nói cấu hình nào timeout); chuyển nhóm 7 xuống chú thích.


### Slide 85 · `h7c0ebb8ea1bded7d_81_276` · Preserve accuracy; optimize the work that is redundant

**#99 [HIGH] [D]**
- Trích: "17 → 12 actions — Both entry paths completed 12/12 scripted objectives."
- Vì sao người nghe lạc: Thí nghiệm mới xuất hiện ở slide tổng kết: "action" là click, bước hay lệnh? Đường nào 17, đường nào 12, ai thao tác? "12 actions" và "12/12 objectives" dễ lẫn.
- Cách sửa: Ghi "scripted run, N objectives: direct UI = x actions, chat = y" theo đúng chiều thật, hoặc bỏ.

**#100 [MEDIUM] [A]**
- Trích: "Use real app workflows and evaluate held-out inputs separately."; "The benchmark supports ... selective local computation in the cases they resolve reliably."
- Vì sao người nghe lạc: Khuyên đánh giá held-out nhưng không có kết quả held-out nào. "Đáng tin trong những ca nó giải đúng" là lập luận vòng.
- Cách sửa: Nói "held-out evaluation: not yet shown" nếu vậy; bỏ câu vòng.


### Slide 86 · `h7c0ebb8ea1bded7d_12_540` · The teacher stays in control

**#101 [HIGH] [A]**
- Trích: "The teacher stays in control" / "Keep valid actions in the application. Preserve the teacher’s intent. Test scenarios. Local execution needs rules and enough context."
- Vì sao người nghe lạc: Kết luận chỉ tóm tắt chatbot; không nhắc input, retrieval, đa dạng, kiểm chứng, tức phần lớn bài và lời hứa ở slide 2. "Teacher stays in control" chưa được trình bày (không có phần review/duyệt) và không có thử nghiệm với giáo viên nào trong cả deck. Các câu rời rạc.
- Cách sửa: 3 ý: hệ làm được gì (kèm số và giới hạn), điều chưa biết (3 đề Toán, câu sai không cờ, chưa thử với giáo viên), vai trò giáo viên đã được cho thấy ở Component 4.

**#102 [MEDIUM] [C]**
- Trích: (toàn deck) không có một lần chạy đầu-cuối
- Vì sao người nghe lạc: Slide 3 cho thấy 4 câu đầu ra, nhưng không bao giờ thấy một yêu cầu đi qua file → dòng kế hoạch → câu nháp → cờ → giáo viên sửa → PDF.
- Cách sửa: Một slide hoặc demo đi một câu qua cả chuỗi, dùng output thật; nếu dựng lại thì ghi "(minh họa)".
