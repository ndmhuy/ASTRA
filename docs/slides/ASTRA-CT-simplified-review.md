# ASTRA CT: so sánh bản gốc (95 slide) với bản rút gọn "FINALL" (71 slide)

Ký hiệu: **O12** = slide 12 bản gốc, **S12** = slide 12 bản rút gọn. Đây là review chỉ đọc, không sửa file Google nào.

## 1. Kết luận

**Lo ngại của chủ deck là đúng ở phần lớn deck.** Nặng nhất là Component 2, mô hình đề thi (1a), xử lý input (1b) và chuỗi quyết định của chatbot. Component 3 giữ được nhiều bảng benchmark, nhưng đứt nhiều mắt xích lý luận, và phần kể về loop v1 đã đổi nghĩa.

**Về mốc thời gian (đọc trước khi trao đổi với bạn làm bản rút gọn):** bản "FINALL" được tạo lúc 12:51 ICT ngày 01/12 (createdTime trên Drive). S18, S19, S25, S27, S28 có cùng object ID với O88–O92 (`_22_299`, `_22_311`, `_22_325`, `_22_342`, `_22_350`). O88–O92 hiện nằm trong Appendix, nhưng theo lịch sử commit, đến khoảng 13:29 chúng vẫn là slide chính của bản gốc. Vì vậy trùng ID **không** chứng minh bạn ấy bỏ bản mới để lấy lại slide cũ. Theo file handoff, lúc 12:30 bản gốc đã có các slide đi sâu (input, planner, pipeline), nên một phần mất mát vẫn có thể là do cắt. Nhiều nội dung của bản gốc chỉ được thêm hoặc làm lại **sau** 12:51 (ví dụ đợt Component 2 lúc 14:14 và slide design pattern), nên một số khác biệt có thể đơn giản là do bản sao chưa có. Review này so hai bản ở trạng thái hiện tại, không tách được hai nguyên nhân cho từng slide.

**Thứ mất đi có hệ thống:**
- Vòng giải bài toán ở O17: "split the problem; in each part, find patterns → abstract → design steps; split again if needed".
- Câu hỏi nối ở cuối mỗi slide, tức lý do vì sao có slide tiếp theo.
- Mẫu "phương án hiển nhiên → hỏng ở đâu → quyết định".

Nhiều slide còn lại có nhãn trụ cột CT, nhưng các nhãn không nối thành một chuỗi.

**Lo ngại không đúng ở một số chỗ.** Bản rút gọn dễ nghe hơn, có cơ chế "giả định → kiểm tra", và thêm phần Review and Export cùng khảo sát người dùng mà bản gốc không có (xem mục 4).

**Ngoài chuyện đơn giản hóa quá mức, một số câu trên slide hiện mâu thuẫn với chính bảng trong cùng deck** (S31, S40, S48, S63...). Nên xử lý các mục ở mục 3 trước khi nghĩ đến việc khôi phục.

## 2. Mất mát lớn nhất, xếp theo giá trị Computational Thinking

### L1. Gần như toàn bộ Component 2 (planning và diversity)
- **Gốc:** O34–O54. **Rút gọn:** chỉ còn S25 (lấy từ O90). S39 Step 1 có một câu "Splitting the exam per the matrix and loading reference knowledge".
- **Lý luận gốc:**
  - Thử "Shortcut 1: one LLM call does everything" (O36), hỏng cả phần facts lẫn cách hỏi.
  - Thử "Shortcut 2: search by topic words" (O37), chỉ có 1/4 phần cần thiết và không bao giờ nói "not in the syllabus".
  - Rút pattern (O38), rồi trừu tượng hóa "one row per question" (O39). Bằng chứng: 1/31 → 31/31 và 25% → 100% (O40, O54).
  - Đưa cho Composer nhiều hơn thì nó chép nhiều hơn (O41).
  - Loại phương án "30 full sample papers" và tách thành Choosing (mutation) với Supply (augmentation) (O42).
  - Câu hỏi = Reasoning + Setting + Rule (O43–O44). Các list ngắn nhân tổ hợp, kèm "morphological box" của Zwicky (O45). Model chọn hay plan chọn (O46). Thuật toán 5 bước: least-used và seeded tie-break (O47).
  - Augmentation/AIG: vì sao LLM chỉ draft còn checks và người phán xét; các phép biến đổi và Reverse có kiểm tra (O48–O53).
- **Còn lại:** một pattern về chunking. Tên component đổi từ "Knowledge retrieval and planning" thành "Knowledge retrieval" (S15, S24). Các ý planner, brief, variety, mutation, augmentation không còn. Chữ "corpus" chỉ còn trong "corpus indexing" (S25), không được giải thích.
- **Vì sao quan trọng:** đây là đoạn đầy đủ nhất về decomposition (và vì sao tách như vậy), abstraction, pattern, thuật toán và trade-off.

### L2. Software design patterns và mô hình đề thi
- **Gốc:** O17–O23. **Rút gọn:** S18–S19 (bản cũ từ O88–O89).
- **Lý luận gốc:** pattern của đề (O18) → giữ 4 thứ vì mỗi thứ quyết định một việc (O19) → 4 cấp Paper/Section/Group/Question để không mất shared passage (O20) → 3 loại câu (O21) → cùng thứ tự, khác chi tiết nên dùng **Template Method, "so not Strategy"**; loại câu chỉ biết lúc đọc slot nên dùng **Factory Method** (O22) → checklist 5 bước (O23).
- **Còn lại:** "Use one schema to generate and verify questions" (S18). Cả hai design pattern, lý do loại Strategy, 4 cấp, "giữ group nguyên vẹn" và "mistake behind each wrong option" đều mất.
- S18 dòng 3 chỉ nói "can share a single question schema", còn lập luận "one rule cannot fit them all" (O21) đã mất.

### L3. Phép so sánh CPU và hai thiết kế song song
- **Gốc:** O69–O70. **Rút gọn:** không còn. S39–S44 chỉ có parallelisation, gantt và bảng.
- **Lý luận gốc:**
  - Tách vai trò làm thời gian chờ tăng từ 93 lên 193 s (O69).
  - CPU gợi hai pattern: fetch/decode chồng nhau dẫn tới Design 1 (pipeline); multi-core dẫn tới Design 2 (mỗi section một lane).
  - Giới hạn của phép so sánh: pipeline tăng throughput, không tăng tốc một lệnh.
  - Cả hai giữ thứ tự compose → draw → solve trong từng section.
  - Trade-off: ở Design 1, "A later Composer can see earlier questions". Có số so sánh 223.8 s và 186.2 s (O70).
- **Còn lại:** "Why have parallelisation at all? SPEED" (S42). Phương án thay thế và trade-off mất. Tiền đề "wait doubled" chỉ còn là chữ nhỏ trong ảnh S33.

### L4. Chuỗi thất bại của loop v1
- **Gốc:** O73–O75. **Rút gọn:** S45–S47, và đã **đổi nghĩa** (xem D1).
- **Lý luận gốc:** lượt giải thứ hai làm số câu đúng **giảm** (58 → 52, false alarms 9 → 19). Hỏng 4–12 câu đúng vì không biết Writer hay Solver sai và không khóa câu sạch. Từ đó v2: tìm người sai → sửa đúng chỗ → khóa câu sạch.
- **Còn lại:** "USELESS... No improvement" (S46). S47 chỉ còn "targeted repair". Nhánh Solver sai / Writer sai và "lock clean items" chỉ còn trong ảnh S50. Ảnh S44 ghi "Next step: ... (Loop v1)" và S49/S50 ghi "v2", nhưng deck không có slide nào cho thấy v1 và số liệu của nó.
- **Vì sao quan trọng:** đây là ví dụ rõ nhất của "thử → hỏng → hiểu vì sao → đổi thiết kế".

### L5. Chuỗi quyết định của chatbot
- **Gốc:** O78–O86. **Rút gọn:** S57–S64.
- **Mất:**
  - Định nghĩa bài toán, ví dụ "Open yesterday's Chemistry exam..." và design goal "correct task outcomes first" (O78).
  - Decision 01: để LLM tự mò UI, hay dùng **Instruction Library** và tái dùng handler, kèm trade-off (O79).
  - Decision 02: "A supported action can still be the wrong action", bảng 4 câu gần giống nhau, và Utterance → goal + target + constraints → grounded workflow → verified effect (O80).
  - P1–P5 và bằng chứng 6/40 → 19/40 (O81).
  - Thuật toán "least computation that is sufficient" nối ngược về P1–P5, "Reject unsupported effects; do not guess" (O82).
  - Nhóm 7 task: 4.531 s → 0.063 s (O84). Quyết định "retain structured intent; improve fallback before expanding local coverage" (O84–O85). 17 → 12 actions (O85). Ba bài học kết (O86).
- **Còn lại:** P1–P5 gộp thành một ô dài mô tả lỗi (S57). S59 có 4 bước nhưng **không có bước chọn local hay LLM**. Hybrid chỉ xuất hiện sau đó, ở S60, như cách giảm chi phí. Không slide nào nói cuối cùng chọn cấu hình nào.
- **S58 CONDENSED/mâu thuẫn:** bỏ "Transient user UI state across local sessions", trong khi gốc dùng current state để xác định target (O81 P3, O82). S59 Step 3 cũng phụ thuộc việc teacher sửa tay.

### L6. Phân rã và thuật toán của input processing (1b)
- **Gốc:** O24–O33. **Rút gọn:** S20–S23.
- **KEPT:** 3/4 pattern về vai trò file (O27 → S22).
- **DROPPED:**
  - One LLM call che 4 việc, mỗi việc một cách hỏng (O25–O26).
  - Pattern "File type cannot tell a file's job" (O27 dòng 4).
  - 6 pattern về độ khó đọc: ảnh chụp bảng, footer giả, merged headers, đọc dở, textbook quá dài (O28–O29).
  - 4 output cho planner (O30), thuật toán 6 bước và "cheapest reliable reader" (O31).
  - Worked example "We never invent what the matrix did not say" (O32).
  - Bảng 4 thất bại có ngày → thay đổi (O33).
- **Còn lại:** một pattern mới "LLMs often hallucinate and fail simple data copying" (S21, không có cột Solution), rồi kết luận dùng script (S23, xem D9).

### L7. Hội đồng ra đề và "mỗi vai được thấy gì"
- **Gốc:** O60–O66. **Rút gọn:** S27, S29, S34–S37.
- **Lý luận gốc:** pattern từ exam board (Cambridge, OCR): người viết, người làm thử trước khi thấy mark scheme, người phán xử (O60). Mỗi vai có Input/Output/**Not given** (O61–O64). Abstraction: Blind Solver **giữ** gì, **bỏ** gì, và vì sao (O65). Thuật toán có nhánh, "repair the owner once" (O66). Một ví dụ x² = 9 / x > 0 đi xuyên suốt cả bốn vai.
- **Còn lại:** bảng vai trò gọn (S29). S27 nói "all four jobs" nhưng cột Pattern không còn liệt kê 4 việc (O91 có liệt kê). Mất "Not given" (Solver không được thấy **sources**), đầu ra "ambiguous", "A mismatch does not prove the writer was wrong", ví dụ xuyên suốt. S39 có "creating a loop" nhưng không nói khi nào dừng (gốc: sửa một lần).
- S39 vẫn để Illustrator (Step 4) trước Blind Solver (Step 5), nhưng lý do "Draw first, so the solver sees what the student sees" (O63) mất.

### L8. Tiêu chí quyết định và quyết định cuối
- **Gốc:** O57 (4 tiers, 7 checks, có "Never Break Good Items"), O77 (chốt Haiku 5.5 Parallel + Loop v2, vì sao không dùng Opus). **Rút gọn:** không còn.
- **Còn lại:** dấu sao trong bảng S49/S50. Không nói theo tiêu chí nào cấu hình đó thắng. Câu kiểu "Sequence + Loop cũng 65/66, sao chọn Parallel?" không có khung để trả lời.
- **Cảnh báo nếu khôi phục O77:** xem mục 3, phần "Có sẵn trong bản gốc".

### L9. Baseline và thuật ngữ benchmark
- **Gốc:** O56 (tên model đầy đủ), O58–O59 (baseline one LLM call: 48/66, 50/66, lỗi không được flag). **Rút gọn:** không còn slide riêng.
- "Baseline" (S32) không được định nghĩa trên slide chữ. "L0" chỉ được giải thích bằng chữ nhỏ trong ảnh S33. "v2", "Suite A/B" không được giải thích. "Haiku" và "Opus" không bao giờ được nói là model Claude.
- Bảng cắt S32 bỏ các cột Wrong Flagged và False Alarms, tức bỏ kết quả chính của việc tách vai (0% → 84.6–92.3%). Số này chỉ còn trong ảnh S33/S38.

### L10. Abstraction của formal specification
- **Gốc:** O6–O8. **Rút gọn:** S6–S8. Chi tiết ở D12.
- Schema S7 không còn thân câu hỏi, nội dung shared passage, statements (true/false), rounding và slot.

### L11. Vòng CT và mạch nối
- **Gốc:** O12 "The four pillars", O17 (vòng lặp và bản đồ "We are here"), câu hỏi nối cuối slide O18–O76. **Rút gọn:** S12 "The core workflow", slide chia section (S17, S24, S26, S51, S56).
- Trình tự Pattern → Abstraction → Algorithm không đủ ở các block: 1b thiếu Abstraction và Algorithm; Retrieval chỉ có 1 pattern; Generation có Pattern → Abstraction, nhưng S39 chỉ liệt kê bước.

### L12. Kết bài
- **Gốc:** O86 "The teacher stays in control", ba bài học. **Rút gọn:** S71 chỉ còn "Thank you" và danh sách nhóm.

## 3. Mục bị bóp méo hoặc không nhất quán

Với các lập luận benchmark/số liệu, mục này chỉ báo cáo, không viết lại.

### Nghiêm trọng

- **D1. Loop v1 (S45–S46 và O73–O75).**
  - S45: "THE ENTIRE PIPELINE tries again". Gốc: "a second pass on mismatches" (O74), Writer viết lại câu bị lệch, câu sạch không bị khóa (O75).
  - S46: "USELESS... Same-inputs means same-outputs. No improvement." Gốc: kết quả **xấu đi** (O73: 58 → 52, false alarms 9 → 19; O74: −4 đến −12 câu). Output giống hệt thì số câu đúng không thể giảm.
- **D2. S31 với S32/S33.** S31: "raise question accuracy by at least 7.6 percentage points over 9 runs". Opus trong S32/S33 đi từ 81.8% (n=1) xuống 80.3%, tức **−1.5 điểm**. +7.6 và +12.1 chỉ đúng cho hai model Haiku.
- **D3. S40 với S43/S44.** S40: câu hỏi sinh độc lập "without affecting accuracy". S44: Haiku 5.5 từ 87.9% xuống 81.8%, Haiku 4.5 từ 80.3% xuống 78.8% (Opus là "fixed"). Bảng cắt S43 không có cột accuracy. Đơn vị cũng đổi: gốc và S39 song song theo **section**, S40 nói theo **question**, trong khi S7 có question group.
- **D4. S48 với S44.** S48: "parallelisation (without looping) also cuts error rate down to 4.55%" (từ Suite B, S49: 63/66). Ở S44 (Suite A), song song làm accuracy của hai model Haiku giảm. Chữ S48 cũng bỏ điều kiện "Haiku 5.5, Suite B" (chỉ còn trong bảng S49), và không nói "Over 3 runs" là 3 run cho mỗi setup.
- **D5. S63, phần trăm.** "decreases fail rate by 36.97%, while a pure LLM cuts it by 175.24%". Không thể **giảm** hơn 100%. Hai số này khớp với phép tính 28.9/21.1 − 1 và 28.9/10.5 − 1. Nếu ý định là mức giảm so với 11 task fail của Direct, phép tính tương ứng sẽ là 3/11 và 7/11, không khớp hai số trên slide. Nhóm tự quyết định.
- **D6. S60–S63 với O84–O85, quyết định và điều kiện.** Ở O84 các cấu hình cộng dồn ("+ Structured intent", "+ Local routing"). Quyết định gốc có điều kiện: "retain structured intent; improve fallback before expanding local coverage" (O84), "Keep verified local paths; investigate fallback failures before expanding coverage" (O85). S60 chỉ nêu hybrid như cách giảm chi phí. S60–S63 không còn quyết định hay điều kiện này, dù bảng S63 cho thấy hybrid đạt 30/38, thấp hơn LLM-first (34/38). Dấu "+" ở tên cấu hình bị bỏ. Các điều kiện đo cũng bị bỏ: "Same current executor and Haiku gateway alias", hai case timeout bị loại khỏi mọi cột, cost tính theo quota chứ không phải hóa đơn, nhóm local được chọn sau khi chạy.
- **D7. S61, nhãn chi phí.** "cuts *total* costs by 16.88%, and *chatbot* costs by 30.69%". Cột trong bảng chỉ là "Est. Chat cost". 16.88% đúng bằng mức giảm Chat cost (0.04557 → 0.03788). 30.69% đúng bằng mức giảm của **phần chi phí tăng thêm so với Direct** (0.00769/0.02506). Slide không nói điều này. Slide cũng không nói hybrid đắt hơn Direct khoảng 85%. "Pure LLM" dễ nhầm, vì Direct cũng gọi LLM ở mọi task (38 Chat calls).
- **D8. S62 với S63/O85.** S62: "the chatbot both decrease time spent and increase task accuracy". S63 chỉ so ba cấu hình **chatbot** với nhau, không có mốc "không dùng chatbot". Bằng chứng chatbot so với UI nằm ở O85 (đã bỏ): 17 → 12 actions, và **cả hai** đường đều đạt 12/12.
- **D9. S23 với O31–O33.** S23: gọi script theo từng loại input, "cost-efficiently and *accurately* (since they are pure, deterministic code-scripts)". Gốc: direct text → đọc ảnh khi cần → một bước AI nhỏ nếu bắt buộc, **teacher xác nhận matrix** (O31), vì "Trusted the parsed matrix. A real row vanished unnoticed." (O33). Bỏ đọc ảnh, người xác nhận, cờ "đọc chưa đủ" và "không bịa". Claim "accurately" mạnh hơn bản gốc.
- **D10. S37, ví dụ toán.** Câu 2 hỏi đồ thị y = x³ + px + q cắt **trục tung** (trục y) bao nhiêu lần. Đồ thị hàm số này cắt trục y **đúng 1 lần**. Cả "3!" (Composer) lẫn "Any of 1, 2, 3" (Blind Solver) đều sai. Đáp án "1, 2, 3" chỉ hợp với **trục hoành**. Slide còn có chữ "WTF", không phù hợp cho bài thi cuối kỳ. Cần tác giả kiểm tra lại đề.
- **D11. S52 với S49/S50 và O66.** S52: "Our system already eliminates mechanical errors". S49/S50: còn 1/66 sai, và cột Flagged ghi 0/1, tức **không được flag**. O66 dùng đúng chi tiết này làm lý do "so a teacher still reviews". S52 đổi lý do thành chỉ còn "pedagogical judgment".

### Vừa

- **D12. S4, S6, S7 với O4, O6, O7.**
  - "images" bị bỏ khỏi input (S4, S6). S22 và S23 cũng không còn nói đến ảnh chụp matrix.
  - Teacher answer key chỉ còn `.json` (S6; O6: .json, .pdf, .docx), trái với export formats ở S5.
  - "Keep: what is **said**" (O6) thành "what is **meant**" (S6).
  - S7 không có **stem/body**. "Shared passage object<title, body>" thành "Question group pair<enum, array<question>>", không chứa nội dung passage.
  - `Options map<enum(a,b,c,d), string>` không còn Statements (kèm topic/level từng ý) và Rounding. Slot "I.3" thành "Section: int".
  - S7 đưa `TikZ` vào spec (chi tiết cài đặt).
- **D13. S35 với O64/O66.** "If the two roles agree, this probability INCREASES." Điều kiện "Agree: no flag (**not a proof**)" (O66) và "A mismatch does not prove the writer was wrong" (O64) bị bỏ.
- **D14. S36 với O65.** Gốc: ghi chú của writer có thể lấp giả định ẩn, trong khi người làm bài không có ghi chú đó. S36: Composer thấy "extra meta-context, lending it an **advantage**... might lead to **hallucinations**". Cơ chế bị đổi.
- **D15. S35 → S36.** S35 và S34 hỏi cùng một câu. S36 hỏi hai lời giải "actually differ" thế nào nhưng không so hai lời giải. Ví dụ S37 là phần phải trả lời, và đang sai (D10).
- **D16. S42 với S43 và S49/S50.**
  - "keeping costs the **EXACT SAME**": S43 đo tokens, chênh khoảng +1.5%, −1.6%, +2.2%. Slide không có số cost.
  - "~40%" là Suite A, loop 0 (S43: 39–45%). Ở Suite B, S50 ghi −18.7% (loop 0), và cấu hình cuối có loop là −16.8% (186.2 s so với 223.8 s).
- **D17. S64 với O83.** Bỏ lệnh "Mở bảng đáp án", câu "cả hai build đều đạt trạng thái đã kiểm tra" (nên không còn tiền đề "cùng kết quả") và caveat "Recorded individual case; ... also differ in UI and context. Not an isolated causal estimate." Một case đơn nằm dưới nhãn "BENCHMARKS". "semantic hybrid" không được giải thích vì Decision 02 đã bỏ.
- **D18. S66 với S67/S69.** S66: "review **one** of our VACT exams". S67: "5 experts · **5 exams** · 125 ratings". S69 có điểm của 5 đề. S66 gọi là "people", S67 gọi là "experts". Thang điểm là mức **hài lòng** và viết bằng tiếng Việt. S70 cũng tiếng Việt, và "Bám sát nội dung" có vẻ được map sang "Alignment with official formats" ở S68. Tác giả nên xác nhận ánh xạ này.
- **D19. S14, S15, S16 với O14–O16.** Câu hỏi sinh ra component 2 là "Where do the facts in the exam come from?" (O14). S14 đổi thành "How do we **check** the information in each question?", S15 thành "How do we **check** the source material?". Cả hai chồng lên component 3. S14 và S15 cũng khác chữ nhau. S16 bỏ "from a prepared corpus of textbooks and past papers" và "before teacher review". Workflow còn 4 bước cho 5 component (chatbot thành câu phụ, vai trò thêm "how to navigate").
- **D20. S20 với O25.** "Originally, we **tried** the naive option". O25 chỉ nói "we **consider** the simplest design". Claim thành lịch sử đã thử. (O33 có ghi "Sent whole scans to a vision model", nhưng đó là việc khác.) Slide cần viết "one LLM call" thay cho "one single LLM".
- **D21. S28 với O92.** "Details set aside: ... costs, **explicit jobs, position**, …". Hai mục mới này không được giải thích. "Explicit jobs" nghe như trái với thiết kế 4 vai rõ ràng. Mất điều kiện "recorded to evaluate, not used to write questions".
- **D22. S18 dòng 1 với O88.** "THPT and V-ACT often repeat familiar exam structures" → consequence "Teachers use different ways to describe the same structure". Consequence không suy ra từ pattern, vì mất vế "Structures are predictable".
- **D23. S57.** Ô "Pattern" mô tả lỗi hệ thống ("accidental edits... usually happen"), gộp ý của P1–P5 và không còn cặp pattern → consequence → solution.

### Nhỏ

- **D24.** S55 "(*) As per slide **49**" trỏ vào bảng benchmark loop. Ý "Remember this!" về hủy approval nằm ở **S53**.
- **D25.** S20 (thuộc Input intake) và **S60–S64** (thuộc Chatbot) mang header "**Generation and Verification**".
- **D26.** S61 đưa bảng chi phí hybrid trước. Sau đó S62 nói "We will also benchmark the hybrid method in the next slide".
- **D27.** Thuật ngữ chưa định nghĩa:
  - "THPT", "V-ACT" (S9; dòng giải nghĩa của O9 bị bỏ).
  - "slot" và "parameterized" (S19, S40; định nghĩa slot ở O7 bị bỏ).
  - "Blind Solver" xuất hiện ở S8 trước khi giới thiệu ở S27/S29 (O8 viết "Independent re-solve agrees").
  - "Structured intent", "Direct operation selection" (S61, S63).
- **D28.** S3 bỏ bản dịch "(high-school chemistry, organic only)" của câu tiếng Việt (O3).
- **D29.** S5 bỏ "Teacher-approved" khỏi định nghĩa output (O5). Ý approve vẫn còn ở S2, S55.

### Có sẵn trong bản gốc, cần biết nếu khôi phục
- **O77** viết Opus tốn "~33–52% more tokens and ~11–39% slower across Parts 1–5". Trong bảng S33/S44 (= O67/O72), Opus L0 **nhanh hơn** Haiku 5.5 (137.9 so với 193.1 s; 84.1 so với 114.4 s) với tokens gần bằng. O74 cũng cho thấy Opus nhanh hơn khi có loop v1. Chỉ riêng baseline (O59) là Opus dùng nhiều tokens hơn rõ rệt. Hãy đối chiếu trước khi đưa O77 trở lại.

## 4. Những gì bản rút gọn làm tốt, nên giữ
- **S2, S4–S5, S9–S11:** chữ ngắn và rõ hơn. "Literature uses written responses" dễ hiểu hơn bản gốc.
- **S14–S15:** câu hỏi gọn (chỉ cần sửa câu 2, xem D19).
- **S16:** ý chatbot chạy xuyên suốt, không phải bước tuần tự, là cách trình bày hợp lý.
- **S27(\*) → S30–S31, S39(\*\*), S40:** nêu rõ "đây là giả định, ta sẽ kiểm tra". Đây là khung CT tốt, nhiều chỗ rõ hơn bản gốc. Hiện hỏng ở câu trả lời (D2, D3), không phải ở cấu trúc.
- **S20, S30, S34, S45, S60, S62:** nhịp câu hỏi → trả lời giúp người nghe theo kịp và ít jargon hơn.
- **S29:** một bảng 4 vai nhìn là hiểu, tốt để mở đầu trước khi đi vào chi tiết.
- **S39:** thuật toán end-to-end 8 bước ở một chỗ. Chỉ cần thêm điều kiện dừng loop.
- **S52–S55 (mới):** Component 4 mà bản gốc gần như không có. Bất biến "sửa câu thì approval mất hiệu lực, chưa verify lại thì chặn export" (S53, S55) là nội dung CT tốt.
- **S59 (mới):** cảnh báo xung đột chat/form, xác nhận trước khi ghi, hủy pending action khi teacher sửa tay.
- **S65–S70 (mới):** khảo sát người dùng, giữ cả điểm thấp. Các số kiểm được đều khớp: 3.52 theo cả tiêu chí lẫn đề, VACT-01 = 86/25 = 3.44.
- **S33, S38, S41, S44, S50:** giữ nguyên các slide báo cáo của O67, O68, O71, O72, O76. S41 giải thích song song bằng hình rất rõ.
- Bỏ breadcrumb dài và các slide Appendix rỗng.

## 5. Bảng ánh xạ theo block

| Block | Gốc | Rút gọn | Trạng thái |
|---|---|---|---|
| Bìa, problem definition, ví dụ | O1–O3 | S1–S3 | KEPT; bỏ bản dịch ở S3 |
| Input/Output hình thức | O4–O5 | S4–S5 | CONDENSED (images, curated/uploaded, Teacher-approved) |
| Formal spec | O6–O8 | S6–S8 | DISTORTED (D12) |
| Scope | O9–O11 | S9–S11 | KEPT; mất giải nghĩa THPT/V-ACT |
| Four pillars, 5 component | O12–O15 | S12–S15 | CONDENSED; câu 2 DISTORTED (D19) |
| Core workflow | O16 | S16 | CONDENSED, DISTORTED một phần |
| Vòng CT, bản đồ | O17 | S17 | DROPPED (chỉ còn slide chia section) |
| 1a pattern, abstraction | O18–O19 | S18–S19 (= O88–O89) | Thay bằng bản cũ; D22 |
| 4 cấp, 3 loại câu | O20–O21 | không còn | DROPPED |
| Design patterns, checklist | O22–O23 | không còn | DROPPED |
| 1b: one LLM call, 4 việc | O24–O26 | S20–S21 | CONDENSED + DISTORTED (D20); S21 là pattern mới |
| Pattern vai trò file | O27 | S22 | KEPT 3/4 |
| Pattern độ khó đọc | O28–O29 | không còn | DROPPED |
| 4 output, 6 bước, ví dụ, thất bại | O30–O33 | S23 | DROPPED / DISTORTED (D9) |
| C2 hai shortcut | O34–O37 | không còn | DROPPED |
| Chunking | O38 dòng 3, O90 | S25 | MOVED từ Appendix; mất ví dụ "put the ball back" |
| Topic pack, row, evidence | O38–O40, O54 | không còn | DROPPED |
| Diversity: choosing | O41–O47 | không còn | DROPPED |
| Augmentation | O48–O53 | không còn | DROPPED |
| Giới thiệu C3, model | O55–O56 | S26, S28 | CONDENSED; mất goal/in/out, tên model |
| Evaluation rules | O57 | không còn | DROPPED |
| Baseline one LLM call | O58–O59 | S32–S33 (dòng Baseline) | CONDENSED |
| Committee pattern | O60, O91 | S27 (= O91) | Thay bằng bản cũ |
| 4 vai | O61–O64 | S29 | CONDENSED (Not given, output, ví dụ) |
| Blind Solver được thấy gì | O65 | S34–S37 | DISTORTED (D10, D13, D14) |
| Thuật toán kiểm tra | O66 | S39 | CONDENSED; mất nhánh, giới hạn 1 lần, "not a proof" |
| Kết quả tách vai | O67–O68 | S30–S33, S38 | KEPT (ảnh); chữ tóm tắt S31 DISTORTED |
| CPU, Design 1 | O69–O70 | không còn | DROPPED |
| Sequence vs Parallel | O71–O72 | S40–S44 | KEPT (ảnh); S40, S42 DISTORTED |
| Loop v1 | O73–O75 | S45–S47 | DISTORTED (D1); bảng v1 DROPPED |
| Loop v2 | O76 | S47–S50 | KEPT; S48 DISTORTED một phần |
| Chọn kiến trúc/model | O77 | không còn | DROPPED |
| Review and Export | không có | S51–S55 | MỚI; D11, D24 |
| Chatbot: bài toán, Decision 01–02 | O78–O80 | không còn (vết mờ ở S58–S59) | DROPPED |
| P1–P5, thuật toán | O81–O82 | S57–S60 | CONDENSED mạnh; bằng chứng DROPPED |
| Ví dụ trước/sau | O83 | S64 | KEPT số; caveat DROPPED |
| So sánh kiến trúc | O84 | S61–S63 | DISTORTED (D5–D8) |
| Engineering judgment, kết luận | O85–O86 | S71 (chỉ tên nhóm) | DROPPED |
| Khảo sát | không có | S65–S70 | MỚI; D18 |
| Appendix | O87–O92 | S18, S19, S25, S27, S28 | MOVED vào thân bài |
| Slide rỗng | O93–O95 | S29, S30 và sau đó | Được viết thành nội dung (đối chiếu theo chủ đề) |

## 6. Kế hoạch khôi phục nhỏ nhất

**Bước 0 (không thêm slide, làm trước):**
- Sửa chữ cho D1, D9–D14, D19–D29.
- Với các mục benchmark/số liệu (D2–D8, D16), nhóm tự đối chiếu và quyết định. Review này không viết lại lập luận.
- D10 (trục tung) cần sửa trước khi trình bày.

**Khi dán slide gốc:**
- Chỉnh lại dòng "Next:", câu hỏi nối và breadcrumb cho khớp slide mới đứng cạnh.
- Dòng nào nhắc slide chưa được khôi phục thì sửa.
- Bỏ dòng "Observed during development; not counted." trên O41.
- Slide C2 dùng ví dụ Q1 (bi, **có** hoàn lại), nên chép một dòng định nghĩa Q1 từ O34 vào slide C2 đầu tiên. Ví dụ ở S38 là bi **không** hoàn lại, cần nói rõ đó là câu khác.

### Tier MUST (theo thứ tự ưu tiên)

| # | Việc | Vị trí | Δ slide |
|---|---|---|---|
| 1 | Thay S45 bằng **O73**, S46 bằng **O75**, bỏ S47 (O75 đã bao ý này). O74 có thể để Appendix | trước S48 | −1 |
| 2 | Chèn **O22**; thêm dòng checklist 5 bước của O23 và một dòng 3 loại câu từ O21 | sau S19 | +1 |
| 3 | Chèn **O37**; thêm hai số của O40 (1/31 → 31/31; 25% → 100%) và dòng định nghĩa Q1 | trước S25 | +1 |
| 4 | Chèn **O41** (Composer chép mẫu) | sau S25 | +1 |
| 5 | Chèn **O43**; gộp từ O42 phương án bị loại và hai nhánh Choosing/Supply; thêm một dòng của O45 "Choices grow by multiplying, not by adding." | sau slide O41 | +1 |
| 6 | Chèn **O47** (thuật toán planner) | sau slide O43 | +1 |
| 7 | Chèn **O69** (CPU); thêm dòng trade-off của O70 "A later Composer can see earlier questions" | sau S39, trước S40 | +1 |
| 8 | Chèn **O57** (4 tiers) | sau S29, trước S30; thêm dòng "Baseline = one LLM call writes the whole paper and its key" và câu model của O56 lên S30 | +1 |
| 9 | Thay S27 bằng **O60** (giữ ghi chú "key assumption to test") | tại S27 | 0 |
| 10 | Thay S36 bằng **O65** (ví dụ x > 0); thêm "Agree: no flag (not a proof)" lên S35 và "Repair the owner once" lên S39 | tại S36 | 0 |
| 11 | Chèn **O79** rồi **O80** (Instruction Library; abstraction ý định) | sau S56 | +2 |
| 12 | Thay S57 bằng **O81** (P1–P5, 6/40 → 19/40); thêm lên S59 "Use local only if a supported rule resolves meaning; otherwise call the LLM." | tại S57, S59 | 0 |
| 13 | Đưa chuỗi quyết định gốc trở lại bằng cách thay S63 bằng **O84**. S61 và S62 do nhóm quyết định theo D6–D8 | tại S63 | 0 |
| 14 | Thay S21 bằng **O26**; thêm dòng 4 của O27 vào S22 | tại S21, S22 | 0 |
| 15 | Chèn **O33** (thất bại → thay đổi); thêm lên S23 dòng "cheapest first" của O31 và "A person confirms the matrix." | sau S23 | +1 |
| 16 | Thêm dòng vòng CT của O17 vào S12 hoặc S17; thêm ba câu kết của O86 vào S71 | S12/S17, S71 | 0 |

**Tổng MUST: +10 và −1 = +9, thành 80 slide.**

Nếu cần ngắn hơn (tùy chọn): gộp S9–S11 (−2), gộp S34–S35 (−1), còn **77**. Có thể chuyển ảnh S33 vào Appendix (thành **76**), nhưng chỉ sau khi đưa Wrong Flagged và False Alarms vào bảng S32.

### Tier NICE TO HAVE

| Việc | Vị trí | Δ |
|---|---|---|
| O20 (4 cấp của đề) | trước slide O22 | +1 |
| O30 (4 output, abstraction của 1b) | sau S22 | +1 |
| O39 (one row per question) | sau S25 | +1 |
| O44 (từ 3 lựa chọn ra câu hỏi) | sau slide O43 | +1 |
| O45 đầy đủ (morphological box) | trước slide O47 | +1 |
| O48 và O53 (augmentation; Reverse có kiểm tra) | sau slide O47 | +2 |
| O70 (Design 1 và Design 2) | sau slide O69 | +1 |
| O82 (thuật toán nối về P1–P5), giữ S59 làm phần an toàn | trước S59 | +1 |
| Thêm "17 → 12 actions" của O85; xem O77 sau khi đối chiếu mâu thuẫn nêu ở mục 3 | cạnh S62, sau S50 | 0 đến +1 |

**MUST + NICE:** 80 + 9 = **89 slide** (90 nếu thêm O77). Bản này gần độ dài gốc, nên chỉ lấy NICE theo thời lượng được trình bày.

## Những gì chưa kiểm tra
- Speaker notes, animation, hyperlink và file Google đang chạy (chỉ dùng text và ảnh đã trích sẵn).
- Đã đọc hết hai file text và xem mọi slide của cả hai deck trên contact sheet. Chỉ mở full-size O57, O74, O75, O77, S33, S37, S38, S44, S50. Chữ nhỏ trên các slide khác và trong ảnh chụp giao diện (S3, S64) chưa được soi từng chữ.
- Số liệu không được đối chiếu với dữ liệu benchmark gốc, report hay code. Chỉ so giữa các slide và tính lại phần trăm. Chi tiết "Suite A/B" lấy đúng như slide ghi.
- Khảo sát: không có dữ liệu thô của VACT-02 đến 05, nên chỉ kiểm được phép trung bình và các hàng VACT-01.
- Nguồn ngoài (Cambridge/OCR, Zwicky/Ritchey, AIG, Self-Instruct...) chưa kiểm.
- Chưa đo thời lượng thuyết trình và chưa dựng thử deck sau khôi phục.
