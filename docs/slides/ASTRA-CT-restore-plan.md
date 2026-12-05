# ASTRA CT: kế hoạch khôi phục (talk 15 phút + appendix về sự tiến hóa của quyết định)

Ký hiệu: **O12** = slide 12 bản gốc, **S12** = slide 12 bản rút gọn "FINALL" (số slide tại thời điểm đọc, 01/12). **R §x** = mục x trong báo cáo benchmark `BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md` của ASTRA (bản đã đọc, ngày 29/11). Chủ phần: **[H]** = Huy (1a, 1b, Component 2, Component 3 phần lý luận); **[N]** = người khác trong nhóm (slide benchmark, chatbot, kết luận, và các slide chỉ có trong FINALL). Chủ của từng slide FINALL cần Huy xác nhận.

Thứ tự làm: **(1) sửa sự thật → (2) dựng talk → (3) xếp appendix → (4) tập và đo giờ.**

## 1. Sổ sự thật

Chỉ liệt kê chỗ **mâu thuẫn** (với báo cáo benchmark, với bảng trong cùng deck, hoặc với toán). Không đòi thêm bằng chứng cho nhận xét quy nạp.

Có hai đợt đo, phải gọi tên khi trích số:
- **v1** (R §3.3): pipeline cũ, Haiku 4.5 và 5.5.
- **v2** (R §3.1, "Suite B" trên slide): pipeline mới, chỉ Haiku 5.5, kiểm tra phân số chặt hơn.

Cả hai đo trên 3 đề toán 22 câu, chủ đề nguyên hàm/tích phân (R §5.3). Số Opus **không có** trong báo cáo này; tôi chỉ thấy trong ảnh bảng trên slide.

### 1A. Sửa trước khi trình bày

| # | Slide | Đang viết | Nguồn nói | Đề xuất (chữ trên slide) | Chủ |
|---|---|---|---|---|---|
| T1 | S37 | Đồ thị y=x³+px+q cắt **trục tung** mấy lần; Composer "3", Solver "1, 2, 3"; có chữ "WTF" | Toán: luôn cắt trục tung đúng 1 lần | Đổi thành **trục hoành** (khi đó 1, 2 hoặc 3 giao điểm đều xảy ra, đúng ý "có thể"). Solver: "Could be 1, 2 or 3. What does 'có thể' ask for?" Bỏ "WTF" | N |
| T2 | S45–S46 | Loop cũ chạy lại **cả pipeline**; cùng input nên cùng output; **không cải thiện gì** | R §2: loop v1 chạy **thêm một lượt Blind Solver** và **gộp mọi cảnh báo**, không tìm ai sai. R §3.3: kết quả **đổi và tệ đi** (H5.5 tuần tự: đúng 58→52/66, báo nhầm 9→19) | "Loop v1 re-checked mismatches without finding who was wrong. Correct 58 → 52 of 66, false alarms 9 → 19 (v1)." | N |
| T3 | O75, ô v1 [H xác nhận] | v1 "tells Writer to rewrite its already-correct item" | R §2 không nói v1 viết lại câu; O73 [H] mô tả đúng như R | Dùng câu của O73. Cần xem code v1: nếu v1 chỉ giải lại thì **vì sao số câu đúng giảm**? Báo cáo không giải thích (đây là câu hỏi, chưa phải kết luận) | H + người làm benchmark |
| T4 | S52 | "Our system already eliminates mechanical errors" | R §3.1: còn 1/66 sai ở mỗi cấu hình v2. R §5.2: cả hai lỗi còn lại là ràng buộc tất định, cần thêm kiểm tra bằng code | "Our system catches and repairs many errors, but not all. The teacher still reviews." | N |
| T5 | S31 | Bốn vai tăng độ chính xác **ít nhất 7,6 điểm** | S32: Opus 81,8% → 80,3% (baseline n=1) | "Haiku 4.5: +7.6 points; Haiku 5.5: +12.1 points (v1, 66 questions each)." | N |
| T6 | S40 | Song song **không ảnh hưởng** độ chính xác | v1: H4.5 80,3→78,8; H5.5 87,9→81,8. v2: H5.5 83,3→95,5 | "Sections are drafted independently. Measured accuracy moved down in v1 and up in v2." | N |
| T7 | S42 (O72 tiêu đề "~40%") | ~40% nhanh hơn, chi phí **y hệt** | v1: nhanh hơn 45,2% và 40,8%; token lệch khoảng ±2%. v2: nhanh hơn 18,7%; token từ ≥126k lên 139k | "v1: about 40–45% faster, tokens within about 2%. v2: 18.7% faster, more tokens." | N |
| T8 | S48 | Loop giảm lỗi 11 lần (16,67%→1,52%); song song giảm còn 4,55% | Phép tính đúng, nhưng là **v2**, khác đợt với S44. R §3.2: trong 12 câu được sửa, **10 câu thuộc một lần chạy** (tuần tự, seed 303: 12/22 → 22/22) | Chỉ cần ghi "(v2)" vào cả hai con số. (Thông tin cho nhóm, không đưa lên slide: 10/12 câu sửa đến từ một lần chạy) | N |

T8 cũng ảnh hưởng T6: chênh lệch tuần tự/song song ở v2 (55 và 63) phần lớn đến từ lần chạy yếu đó (R §3.2: tuần tự 21, 22, 12; song song 22, 21, 20).

### 1B. Chủ slide quyết

| # | Slide | Vấn đề | Đề xuất | Chủ |
|---|---|---|---|---|
| T9 | O75, O76, O77 | "+12 fixed" là cộng hai cấu hình khác nhau (+10 tuần tự, +2 song song). "0 false alarms" chỉ đúng cho **song song**; tuần tự còn 2 (R §3.1) | "Sequential +10, parallel +2; no correct item broke. Parallel: 0 false alarms; sequential: 2." | N (H xác nhận ô trên O75) |
| T10 | O77 | "Opus ~33–52% more tokens, ~11–39% slower". Bảng O72/O74 cho thấy Opus **nhanh hơn** và token gần bằng (baseline thì Opus tốn token hơn) | Bỏ câu này cho đến khi có người chỉ ra nguồn. "wins all 4 tiers" chỉ giữ nếu 4 tier được định nghĩa trong talk (O57) | N |
| T11 | O76 ghi chú cuối | Baseline chặt chỉ qua 1/3 "**proving** that strict verification requires the multi-agent pipeline" | Bỏ vế "proving..."; giữ con số | N |
| T12 | S63 | "pure LLM cuts it by **175.24%**": tỉ lệ lỗi không thể giảm hơn 100% (số này khớp phép chia 28,9/10,5 − 1) | Bỏ câu phần trăm; để bảng và quyết định của O84: "Decision: retain structured intent; improve fallback before expanding local coverage." | N |
| T13 | S61 | "cuts total costs by 16.88%": đó là Chat cost so với bản LLM-first; so với Direct, hybrid **đắt hơn** | "Est. Chat cost: hybrid is 16.88% below LLM-first and above direct selection." | N |
| T14 | S23 | Đọc file bằng code **tất định thuần túy** | O31: đọc ảnh và bước AI nhỏ khi cần; O33: người xác nhận matrix | Dùng chữ 1b ở mục 2 | H |
| T15 | S66 so với S67–S69 | "5 người xem **một** đề" so với "5 experts, **5** exams, 125 ratings" | Xác nhận rồi sửa S66. (Bảng S70 tính ra 3,44, khớp VACT-01) | N |
| T16 | S55 | "As per slide 49" | Trỏ sang slide review đúng số sau khi sắp lại | N |

Chưa kết luận được: O70 ghi 223,8 s cho "Design 1" (pipeline). Handoff ghi rằng lần đo tuần tự có thể là một làn tuần tự thuần, không gối đầu. Vì vậy **không đưa dòng thời gian này lên talk** trước khi xem code.

Report docx trong repo viết theo slide, nên cũng đang chứa một số câu ở trên; sửa sau khi chốt sổ này.

## 2. Talk chính: mỗi quyết định một slide, bốn nhịp

Khuôn chung, **in trên slide** (thầy chấm bằng slide nên không để phần lý luận chỉ nằm trong lời nói):

| Nhịp | Câu hỏi | Trụ cột CT |
|---|---|---|
| **Obvious** | Cách làm hiển nhiên là gì? | điểm xuất phát |
| **But** | Nó hỏng ở đâu? Một ví dụ cụ thể | Decomposition |
| **We observe** | Cái gì lặp lại? 2–3 pattern | Pattern recognition |
| **Therefore** | Giữ gì, bỏ gì, làm theo bước nào | Abstraction + Algorithm |

Cuối mỗi slide: `Evolution: A#`. Mọi số benchmark ghi **(v1)** hoặc **(v2)**. Chữ có nhãn *(mới)* là câu nối tôi viết thêm; còn lại rút từ slide đã nêu.

### 2.1 Danh sách slide và giờ

| # | Slide | Nguồn | Giờ | Chủ |
|---|---|---|---|---|
| 1 | Title | S1 | 0:15 | N |
| 2 | Problem definition + một ví dụ | O2, O3 | 0:35 | H |
| 3 | Inputs, outputs và abstraction của chúng | O4–O6 | 0:45 | H |
| 4 | CT map: vòng giải bài + 5 component | O15, O16, O17 | 0:35 | H |
| 5 | **D1** Exam model | O18–O23 | 1:10 | H |
| 6 | **D2** Input processing | O25–O33 | 1:20 | H |
| 7 | **D3** Retrieval và plan row | O36–O40 | 1:00 | H |
| 8 | **D4** Diversity (+ một dòng augmentation) | O41–O48 | 1:00 | H |
| 9 | **D5** Ai kiểm tra: bốn vai | O58–O65 | 1:15 | H |
| 10 | Số đo: one LLM call so với tách vai, kèm cái giá | O59, O67 (rút còn 4 dòng Haiku) | 0:35 | N |
| 11 | **D6** Cắt thời gian chờ | O69–O72 | 0:55 | H + N |
| 12 | **D7** Vòng sửa | O64, O66, O73–O76 | 1:10 | H + N |
| 13 | Cấu hình chốt | O76, O77 | 0:25 | N |
| 14 | Review and export | S52–S55 | 0:40 | N |
| 15 | **D8** Chatbot: hành động và ý định | O79, O80 | 0:50 | N |
| 16 | **D9** Chatbot: khi nào dùng local, khi nào gọi LLM | O81, O82, O84 | 1:00 | N |
| 17 | Khảo sát người dùng | S65–S70 gộp một slide | 0:45 | N |
| 18 | Kết luận (cả hệ thống, không chỉ chatbot) | O86 + *(mới)* | 0:45 | N |

Tổng đúng **15:00**, 18 slide, **không có đệm**. Bảy người đổi lượt sẽ tốn thêm giờ, nên chia theo khối liền nhau và tối đa 3–4 người nói. Nếu tập mà quá giờ: gộp slide 13 vào 12, rồi chuyển slide 10 vào appendix và giữ một dòng số trên slide 9.

Tên model Claude (câu disclaimer ở O56) phải xuất hiện trước lần đầu nhắc "Haiku", tức ở slide 9.

### 2.2 Chữ cho từng slide quyết định

#### Slide 6: Input processing (mẫu đầy đủ)

**Title:** One LLM call for every file? Four jobs hide inside it

- **Obvious:** Feed every file into one LLM call: the request, a matrix photo, a sample paper, a 200-page textbook. (O25)
- **But** it hides four jobs (O26):
  - Find the right pages: most of the 200 are off-topic.
  - Read hard files: a scan has blurred cells.
  - Keep structure: the photographed matrix becomes a flat paragraph.
  - Tell file roles apart: a sample's inorganic question is copied as a rule.
- **We observe** (O27, O28):
  - The same file type, PDF, can be a matrix, a sample or a textbook.
  - Reading difficulty varies page by page: a repeated footer can make a scan look readable.
- **Therefore** (O30, O31, O33):
  - Keep four outputs: **requirements, style examples, knowledge excerpts, findings**. Ignore extension, fonts, layout.
  - Inventory → Role → Cheapest reliable reader → Extract → Check → Hand off.
  - A person confirms the matrix, because a real row once vanished unnoticed.

`Evolution: A2`

#### Slide 5: Exam model

**Title:** What is an exam, to a system?
- **Obvious:** A flat list of questions. (O20)
- **But:** It loses the shared passage; a split group loses facts it needs. (O18, O20)
- **We observe:** Structure and types repeat, wording does not. Every type goes draft → key → check and differs only inside those steps. (O18, O22)
- **Therefore:** Paper → Section → Group → Question. Keep sections and points, question type, shared material, the mistake behind each wrong option. One checklist: **Template Method** for the shared order, **Factory Method** to create the author from the type. (O19, O20, O23)

`Evolution: A1`

#### Slide 7: Retrieval and plan row

**Title:** Where do each question's facts come from?
- **Obvious:** One LLM call with the request and many sample papers. (O36)
- **But:** Nothing picks out the rule or the typical mistake. Next try, search by topic words: it covered 1 of 4 needed parts and never said "not in the syllabus". (O36, O37)
- **We observe:** Passages matching topic words often miss a condition the question needs. Fixed-length cuts split a condition from its example. (O38)
- **Therefore:** One plan row per question; cut sources at natural boundaries; a topic pack (rule, example, mistake). Needed parts: 25% → 100%. (O39, O40)

`Evolution: A3`

#### Slide 8: Diversity

**Title:** How do we get new questions, not renumbered samples?
- **Obvious:** Give Composer more samples, such as 30 full papers. (O42)
- **But:** More tokens and data, and it may still repeat. Composer usually keeps a sample's steps and changes only the numbers. (O41, O42)
- **We observe:** A question is three choices: **reasoning, setting, rule**. Parts from different samples can form a new sensible question. (O43, O45)
- **Therefore:** The planner picks one brief per row: fits the row → least used → saved random seed. 4 × 5 × 3: up to 60 briefs from 12 entries. When lists are short: the LLM drafts new entries, checks filter, a person approves. (O45, O47, O48)

`Evolution: A4–A5`

#### Slide 9: Four roles

**Title:** Who checks the answer?
- **Obvious:** One LLM call writes the whole paper and its key. (O58)
- **But:** Haiku 5.5 got 16 of 66 wrong and flagged none (v1). (O58)
- **We observe:** In formal exam boards, an author writes, a subject expert sits the paper before seeing the mark scheme, and a reviewer decides. (O60)
- **Therefore:** Composer, Illustrator, **Blind Solver** (never sees the key or sources), Reviewer (names who must fix). Agreement is not a proof. (O61–O66)

`Evolution: A6`

Slide 10 (v1, Haiku 5.5): one LLM call → one section at a time with four roles: correct 50 → 58 of 66; wrong items flagged 0 of 16 → 7 of 8; false alarms 9; wait 93 → 193 s; tokens about 9.8k → 70.5k. *(mới)* "Roles, prompts and checks changed together." (ý ở O65)

#### Slide 11: Cut the wait

**Title:** The wait doubled. Borrow two CPU patterns
- **Obvious:** Write one section after another.
- **But:** The wait went from 93 s to 193 s per paper (v1). (O69)
- **We observe:** A CPU overlaps fetch, decode, execute (pipeline); a multi-core CPU runs independent tasks side by side. (O69)
- **Therefore:** Two designs: overlap the steps, or one lane per section. We take one lane per section. *(mới)* v1: 193 → 114 s, tokens about the same, correct 58 → 54 of 66. v2: 182.6 → 148.4 s, more tokens (≥126k → 139k), correct 55 → 63. Speed is the reason; accuracy moved both ways. (R §3.1, §3.3)

`Evolution: A7`

#### Slide 12: Repair loop

**Title:** Solving again is not repairing
- **Obvious:** Check the paper again and keep every warning, without asking who erred. (O73, R §2; cơ chế chính xác chờ T3)
- **But:** Correct fell 58 → 52 of 66; false alarms rose 9 → 19 (v1, Haiku 5.5, sequential). (O73)
- **We observe:** A mismatch does not prove the writer was wrong. (O64)
- **Therefore:** The Reviewer finds who erred; repair that owner once; solve again; other items stay unchanged. v2: sequential 55 → 65, parallel 63 → 65 of 66; no correct item broke. One wrong item was left unflagged in each, so the teacher still reviews. (O66, O76, R §3.1)

`Evolution: A8`

Slide 13 (v2): **Haiku 5.5, parallel + one targeted repair:** 65/66 correct, 0 false alarms, 186.2 s; same accuracy as sequential + repair, 16.8% faster. Phạm vi ghi dưới chân: "3 calculus papers, 66 questions." Không đưa so sánh Opus lên talk khi T10 chưa giải quyết.

#### Slide 15–16: Chatbot [N quyết]

- **D8. Obvious:** the LLM finds the operation and decides how to run it. **But:** slow, hard to control; a supported action can still be the wrong one. **We observe:** open-ended wording, a limited set of supported actions; "read", "check again" and "how do I edit" need different handling. **Therefore:** Instruction Library + goal, target, constraints → verified effect. (O79, O80)
- **D9. Obvious:** call the LLM for every request. **But:** cost and waiting. **We observe:** P1–P5. **Therefore:** local rule only when it resolves the meaning, else the LLM. Direct 27/38, structured intent 34/38, hybrid 30/38. **Decision:** retain structured intent; improve fallback before expanding local coverage. (O81, O82, O84)

Giữ ghi chú điều kiện đo của O84 (bỏ 2 ca timeout; cost tính theo quota).

#### Slide 14, 17, 18

- **14:** dùng ba ý của FINALL: sửa câu thì mất duyệt; phải verify lại; chặn export cho đến khi giáo viên duyệt.
- **17:** một bảng tiêu chí (S68) và điểm trung bình 3,52/5; làm T15 trước.
- **18:** ba bài học của O86, thêm một dòng cho toàn hệ thống *(mới)*: "Obvious first, find where it breaks, keep only what the next step needs."

## 3. Appendix: sự tiến hóa của quyết định

Slide đầu appendix là **A0 · Decision log**, bản đồ cho người chấm:

| Decision | Obvious start | Final | Slide | Appendix |
|---|---|---|---|---|
| Exam model | flat question list | 4 levels + one checklist | 5 | A1 |
| Input processing | one LLM call | 6 steps, 4 outputs | 6 | A2 |
| Retrieval | one LLM call, then topic search | plan row + topic pack | 7 | A3 |
| Diversity | more samples | planner picks a brief | 8 | A4, A5 |
| Checking | one LLM call | four roles, blind solve | 9–10 | A6 |
| Waiting time | one section at a time | one lane per section | 11 | A7 |
| Repair | solve again | find who erred, repair once | 12–13 | A8 |
| Chatbot | LLM finds operations | library + intent + selective local | 15–16 | A9 |

Mỗi khối mở đầu bằng `Back to slide #`. Giữ thứ tự thời gian: thử gì → hỏng gì → đổi gì.

| Khối | Slide giữ | Cần sửa khi dán | Chủ |
|---|---|---|---|
| A1 Exam model | O18, O19, O21, O22, O23 | "Next:" và breadcrumb | H |
| A2 Input | O26–O29, O32, **O33 (failures có ngày)** | như trên | H |
| A3 Retrieval | O35, O37, O38, O39, O40 | như trên | H |
| A4 Choosing | O41–O47 | phân biệt Q1 (có hoàn lại) với ví dụ S38 (không hoàn lại) | H |
| A5 Augmentation | O48–O54 | | H |
| A6 Roles | O56, O60–O66, O67, O68 | O67 ghi (v1) | H + N |
| A7 Parallel | O69–O72 | T7; kiểm tra dòng thời gian O70 | H + N |
| A8 Loop | O73–O77 | T3, T9, T10, T11. Thứ tự: v1 là gì → số v1 → v2 là gì → số v2 | H + N |
| A9 Chatbot | O78–O85 | T12, T13 | N |

Không dùng lại O87–O92 (slide tổng quan cũ và slide ngăn cách); nội dung của chúng đã nằm trong A1–A8.

Giả định cần kiểm tra: **thầy có chấm cả appendix**. Kế hoạch này vẫn an toàn nếu thầy chỉ lướt, vì chuỗi bốn nhịp của mọi quyết định đã nằm trên slide chính.

## 4. Chọn deck nền

| Phương án | Được | Mất |
|---|---|---|
| **Dựng trên bản sao của bản gốc (đề xuất)** | Chuỗi O đã có sẵn cho appendix; chỉ cần mang S52–S55 và S65–S70 sang | Phần trình bày mà nhóm thích ở FINALL phải mang sang hoặc làm lại |
| Dựng trên FINALL | Giữ theme và chữ của nhóm | Phải chép khoảng 50 slide sang deck do người khác sở hữu, lệch theme |

Yếu tố quyết định: phần lớn nội dung appendix đang nằm ở bản gốc, còn phần cần mang sang chỉ khoảng 10 slide. Làm trên **bản sao**, không sửa hai file hiện có.

## 5. Thứ tự thực hiện

1. Gửi nhóm mục 1; người phụ trách chốt T2, T3, T9, T10, T12, T15.
2. Làm bản sao deck; dựng slide 5–9, 11, 12 (phần [H]).
3. Xếp appendix A0–A8; để A9 cho người làm chatbot.
4. Nhóm làm slide 10, 13–18.
5. Tập có bấm giờ; cắt theo thứ tự ở mục 2.1.

## Chưa kiểm tra

Code benchmark và code loop v1; nguồn số Opus; dữ liệu khảo sát thô; speaker notes; thời lượng thật khi tập. Chữ ở mục 2.2 chưa được dựng lên slide nên chưa biết có vừa một slide hay không; slide 6, 8 và 11 dễ bị chật.
