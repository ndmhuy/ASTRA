# Cross-check: Part D

Compared `ASTRA-CT-part-d.md` with `ASTRA-CT-agent-evidence.md`, the source records
at ASTRA commits `37e5004`, `ad19498`, `83c2263`, and `e1d7af2`, and the audit notes
in `review-evidence.md` (especially E1–E3, E8–E10 and the numerical audit ledger).
Part D was not edited. Its main numbers are mostly transcribed correctly; the
following wording will make their denominators and evidence status harder to
misread.

## D1 — Chatbot evidence

### The offline total is correct, but say what is being counted

The `197` total is `153` semantic records + `21` workflow scenarios + `23`
adversarial fixtures. The workflow scenarios contain `28` turns. These are not
197 independent live conversations: offline expected frames are supplied by the
fixtures, `upstreamAttempts=0`, and `modelMetrics=null`. The report partitions the
197 entries into 101 development and 96 evaluation entries. Labels are synthetic
and require review; this is an initial representative subset, below the stated
approximately 700-record coverage target.

Replace D1’s evidence sentence with:

> **Offline corpus:** 197 mục gồm 153 bản ghi ngữ nghĩa, 21 kịch bản hội thoại qua 28 lượt, và 23 ca đối kháng; 101 mục phát triển, 96 mục đánh giá. Bộ chạy dùng khung kết quả kỳ vọng có sẵn, không gọi model (`upstreamAttempts=0`, `modelMetrics=null`). Đây là kiểm tra khung và đường xử lý, không phải 197 lượt model hiểu lời tự do.

Add to the speaker note or limitation:

> Nhãn của fixture là dữ liệu tổng hợp cần nhóm xem lại; đây mới là tập đại diện ban đầu, chưa đạt mục tiêu bao phủ khoảng 700 mục.

Keep the existing distinction that the four dialogue examples are proposed test
inputs, not four observed successful operations.

### Live counts must distinguish valid responses from successful tasks

The recorded 27 November automated phase has eight upstream attempts: seven
canonical HTTP 200 responses and one timeout. Product outcomes partition those
eight into four successful remote workflows, one product failure later corrected,
two harness exclusions (fresh conversations invalidated memory acceptance), and
one timeout. Two local successes used no upstream calls. Later notes record the
same session at 12 attempts; eight describes this automated phase only. The phase
made zero exam generation, approval, or export requests. A schema-valid canonical
frame is not necessarily a successful workflow or correct interpretation.

Replace the D2 chatbot evidence cell with:

> **Pha tự động 27/11:** 8 lần gọi upstream: 7 phản hồi HTTP 200 có khung ngữ nghĩa hợp lệ và 1 timeout. Trong đó 4 workflow từ xa thành công, 1 lỗi sản phẩm được sửa sau đó, 2 lượt bị loại khỏi nghiệm thu bộ nhớ do harness mở nhầm hội thoại, và 1 timeout. Hai lượt thành công cục bộ không gọi model. Số 8 chỉ thuộc pha này; ghi nhận sau đó cho biết usage của cùng phiên lên 12.

Replace or extend its limitation with:

> Khung hợp lệ chỉ là kết quả cấu trúc, không đồng nghĩa thao tác hội thoại thành công hay hiểu đúng tổng quát. Pha này không tạo đề, duyệt đề hoặc xuất tệp; không có phép đo ngữ nghĩa độc lập hay chấm chất lượng trên yêu cầu người dùng mới.

## D2 — Benchmark denominators and claim limits

### Targeted repair: retain the three-run labels and one missed error per configuration

The N7 denominator is three runs labelled `101`, `202`, and `303`, each with 22
questions, for 66 questions per configuration. These labels do not establish
independent randomized seeds. N7 reports 55→65/66 for sequential v2 and 63→65/66
for parallel v2. Each final configuration still has one wrong question that was
not flagged. N7 reports zero degraded questions across six v2 runs; keep that as
an observation in this sample. The “correct” labels, grading procedure, and
external receipts were not independently audited for this cross-check.

Replace the first table cell’s v2 parenthetical with:

> N7 báo sau sửa 65/66 câu ở mỗi cấu hình; mẫu số là 3 lượt mang nhãn 101/202/303 × 22 câu, không phải 66 câu độc lập. Mỗi cấu hình còn 1 câu sai không bị cờ. N7 ghi nhận 0 câu thoái hóa trong 6 lượt v2; đây chỉ là quan sát trên mẫu này. Cách gán nhãn “đúng” và biên nhận gốc chưa được kiểm độc lập ở đây.

Add the comparison caveat:

> Vòng v1 lịch sử có kết quả giảm sau sửa ở các cấu hình được báo cáo, còn các lượt v2 ở trên tăng theo nhãn N7. Đây không phải phép so sánh nhân quả ghép cặp giữa v1 và v2: hợp đồng, prompt và quy trình đã thay đổi.

If D includes timing, identify it as N7’s reported mean wall-clock seconds per
22-question run, averaged across the three labelled runs; it includes model
processing and PDF compilation, excludes setup/scoring/code changes, and seed/run
101 includes accumulated execution before checkpoint continuation. Do not infer
independent run replication or teacher review time from it.

### RAG retrieval score: name its actual denominator

The E-R2 suite has 40 cases (32 positive and 8 negative/gap cases). Curriculum
Precision is averaged over 31 positive cases with expected curriculum prefixes;
one positive case has no expected prefix and is excluded from that metric. The
reported values 0.4570→0.9032 are not a pass rate over 40 cases and not answer
accuracy. The separate gap result is 7/8 negative cases.

Replace D2’s retrieval evidence cell with:

> **E-R2 trên 40 ca:** 32 ca dương, 8 ca cần báo thiếu/từ chối. `Curriculum Precision` tăng từ 0,4570 (`flat_hybrid`) lên 0,9032 (`tp_structured`), lấy trung bình trên 31 ca dương có tiền tố chương trình kỳ vọng. Báo cáo ghi nhận xử lý đúng 7/8 ca âm ở chỉ số gap riêng. Đây không phải tỷ lệ 40 ca đạt, độ đúng đáp án, hay bằng chứng đã đọc đủ tài liệu.

### RAG on/off completion: distinguish scheduled runs, TeX, PDF, and paired evidence

E-R4’s 12 are scheduled generation runs: two cases × three run labels × two RAG
arms. Each run may contain multiple provider calls and checkpoint continuations.
Only three runs reached final TeX; all were `case_01` (two `rag_off`, one
`rag_on`). Thus there is only one fully completed off/on pair, and no `case_02`
run completed end-to-end. The 252 evaluated questions are not 12 complete
22-question exams; the harness mixes final questions from completed runs with
Composer first-pass questions from failed runs. The report states that no PDF
compiled successfully and cites the local TeX environment, but the checked-in
harness sets `latex_compile_status="not_run"` for runs that fail before the
compile stage. The underlying ignored per-run receipts were not opened. Therefore
do not claim every run attempted compilation and failed.

Replace the flow row with:

> **E-R4:** 12 lượt sinh theo lịch (2 bộ đề × 3 nhãn lượt × 2 nhánh), không phải 12 lần gọi model. Có thể có nhiều lần gọi/tiếp tục checkpoint trong một lượt. Báo cáo ghi 3/12 lượt tới TEX cuối: 2/6 không RAG và 1/6 có RAG; cả ba thuộc `case_01`, chỉ tạo được một cặp hoàn tất hai nhánh. Không có `case_02` hoàn tất. Báo cáo không ghi nhận PDF biên dịch thành công.

Add this limitation:

> N8 viết `compile_failed` cho mọi lượt, nhưng harness đánh dấu `not_run` cho lượt dừng trước bước biên dịch. Chưa mở biên nhận từng lượt để phân biệt số lần biên dịch thật sự được thử; vì vậy chỉ khẳng định không có PDF thành công được báo cáo, không khẳng định cả 12 lần đều thử biên dịch và thất bại.

Replace the Solver P3 follow-up sentence with:

> N8 **báo cáo quy** 6/9 lượt thất bại cho hợp đồng Solver P3 về đơn vị hoặc dấu %. Đây là phân loại nguyên nhân trong báo cáo, không tự chứng minh RAG không ảnh hưởng đến lỗi hay chỉ số khác. Việc kiểm tra hợp đồng và chạy lại 12 lượt là hướng tiếp theo được đề xuất, chưa phải kết quả đã có.

## Claims that already read safely

- D1 labels its dialogue examples as a proposed test set and says the offline set
  does not measure live understanding; keep both caveats.
- D2 separates retrieval, generation and conversation rather than combining their
  scores. Keep the statement that no full conversation-to-approved-PDF path was
  demonstrated.
- D2’s current “PDF not reported successful” wording is safer than repeating the
  report’s blanket `compile_failed`; preserve that cautious status while adding
  the harness/receipt explanation above.
- D does not quote the separate 252-question automated RAG judge result. Keep it
  out unless needed. If added, state that the set is `10×22 + 2×16` question
  outputs mixed from final completed runs and first-pass outputs from failed runs;
  the judge used the same reported model family, saw Composer keys/solutions, and
  was blind to the RAG arm only. It is neither human gold nor an independent
  blind-Solver score.

## Sources checked

- `docs/slides/ASTRA-CT-agent-evidence.md`, chatbot and targeted-repair evidence.
- `docs/slides/review-evidence.md`, especially E1–E3, E8–E10 and its numerical
  audit ledger.
- ASTRA `37e5004:eval/agent-semantic/offline-results.json` and
  `eval/agent-semantic/semantic-corpus.jsonl`, `workflow-scenarios.json`,
  `adversarial-corpus.json`.
- ASTRA `ad19498:docs/agent-main-v2/LIVE_CHAT_RESULTS.md` and
  `eval/agent-semantic/live-20261127.json`.
- ASTRA `83c2263:docs/reports/RAG_BENCHMARK_REPORT.md` and the E-R2/E-R4
  harness/status behavior at `1ace642:src/exam_baseline/benchmarks/rag_ablation.py`.
- ASTRA `e1d7af2:docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md`.

No application, benchmark, model, browser, compiler or deployment was run for
this cross-check. Reported results were checked against files and source code,
not independently reproduced.
