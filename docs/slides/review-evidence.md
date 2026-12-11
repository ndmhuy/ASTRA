# Evidence audit — ASTRA CT draft by Xingchi

Audit date: 2026-12-01. For the slide author and reviewer. Reviewed [ASTRA-CT-draft-xingchi.md](ASTRA-CT-draft-xingchi.md), all 20 slides and notes, against N1–N10 and relevant ASTRA Git source. This report proposes wording only; the draft was not edited.

The principal benchmark scores are transcribed correctly. The most consequential corrections concern the RAG metric’s denominator and the claim that every RAG run had `compile_failed`. Other corrections clarify repair routing, warning counts, token completeness and timing units. Main/branch separation and the proposed status of mutation/augmentation are supported at the draft’s frozen commits.

## Evidence boundary and reproducibility

- Draft SHA-256: `58e073b0deec01ea95e5c0ded5d642dabf02bc4ef61118cec807f14638007462`.
- ASTRA repository read: `/Users/huynguyen/Documents/ASTRA`. Its working HEAD is `1035b9efac220f177a47fb0da822a3f52f8597e4`; implementation claims were checked with `git show`/`git grep` against the pinned objects, not that old working tree.
- Core snapshot: `dda66661fcc8cde37c85e7d55d8857ecb8cc9764`. Frontend refresh: `1ace6422011fb180e98e4a00bcae2c4d5f4b08a3`. Benchmark runtime cited by N7: `3cd28cd9bfcc3d5ab4294601ddc1ad041038c7b4`.
- N2–N4 were read in `/Users/huynguyen/Documents/ASTRA/tmp/astra-workflow-delivery-2026-11-30-reviewed/docs/slides/`. They are local delivery artifacts, including review revisions that the delivery notes say were uncommitted. Their hashes are recorded below.
- N5–N9 were read at `1ace642`; relevant earlier commits and branch objects were inspected separately. Git ancestry was checked without fetching or consulting GitHub. OPEN PR status on 30 November remains attributed to the delivery record; Git objects alone cannot verify GitHub PR state.
- Only static source inspection, JSON/count checks and arithmetic were performed. No application, tests, model, compiler, browser, deployment or Windows session was run. N7’s external Windows receipts and N8’s ignored `runs/` receipts were not opened. Reported experimental results remain reported evidence, not independently reproduced measurements.
- Lecturing checkout comparison returned `HEAD...main = 0 3`; the latest local main AGENTS was also inspected. No checkout, branch, index, source or governance file was changed for this artifact-only task.

| Local artifact | SHA-256 |
| --- | --- |
| `astra-workflow-inventory.md` | `c853338bdd8e329031e3af540b1ac76d6598c47983cd10d6a9ef7077b9b08741` |
| `astra-workflow-cold-read.md` | `9fb890bd2d85ad5e89196cd13a5ec761b899259489c5d9dc770d72f5b08874a7` |
| `astra-workflow-delivery-notes.md` | `c82551cebc01137a6ae2e2c7052feb9763f6e7d55772d5e8f90b998b15f0b688` |
| `astra-workflow-check-receipt.json` | `0b3407ae9fb0907c3002abc20dae9f7529f6ea4877d91a0466561fa65cafc582` |

ASTRA references below use `commit:path:line`. “Confirmed” means a mismatch or an omitted qualification is demonstrable in these files. “Evidence gap” means the claim cannot be independently established from the available receipts; it does not establish that the reported result is false.

## Corrections and exact replacement wording

### E1 — High: E-R2’s metric is not accuracy over 40 cases

**Draft:** slide 07, line 196: “trên 40 trường hợp ma trận: độ chính xác theo chương trình từ 0,457 … lên 0,9032”.

**Finding — confirmed metric/denominator ambiguity.** N8 §3 calls this `Curriculum Precision`, not overall retrieval accuracy. The suite has 40 cases: 32 positive and eight gap cases. One positive case, `MTX_32`, has no expected curriculum prefixes. Code computes a per-case fraction of retrieved curriculum IDs matching expected prefixes, then averages the 31 positive cases with a defined value. The eight negative cases contribute to gap accuracy/FPAR separately. Thus 0.9032 is neither 90.32% of 40 cases passing nor exam correctness.

**Evidence:** `1ace642:docs/reports/RAG_BENCHMARK_REPORT.md:97`; `1ace642:eval/matrix_benchmark_toan.json`; `1ace642:rag_workflow/eval_ofat.py:266`, `:376`, `:427`. Static JSON counting confirmed 40/32/8 and 31 positive cases with curriculum prefixes.

**Replace the evidence paragraph with:**

> N8 báo cáo E-R2 gồm 40 ca ma trận: 32 ca dương và 8 ca cần báo thiếu hoặc từ chối. Chỉ số Curriculum Precision — tỷ phần ID chương trình truy xuất khớp các tiền tố kỳ vọng, lấy trung bình trên 31 ca dương có nhãn tương ứng — là 0,4570 ở flat_hybrid và 0,9032 ở tp_structured. Đây không phải tỷ lệ 40 ca vượt kiểm tra hoặc độ đúng đáp án.

Keep the out-of-scope limitation. More concrete optional wording:

> tp_structured báo đúng trạng thái thiếu/từ chối ở 7/8 ca âm; ca MTX_40 về vật lí hạt nhân vẫn được trả ready trong bộ thử Toán.

The latter is N8’s reported gap result (`0.8750`, FPAR `0.1250`), not a new replay.

### E2 — High: “PDF đều compile_failed” collapses failed compilation and compilation not attempted

**Draft:** slide 19, line 469: “N8: 3/12 lượt tới tệp TEX cuối; PDF đều compile_failed”.

**Finding — confirmed report/code conflict.** The draft accurately repeats N8’s prose, but N8’s blanket claim conflicts with its checked-in harness. `_failed_exam_record` sets `latex_compile_status="not_run"`; only the successful extraction path calls `_try_compile_tex`. The harness blob is identical at the report commit `83c2263` and `1ace642` (`c2f23ff88ab7592add543fcaacf94e4ee8c502b8`). This is not merely a later code change. Without original run receipts, do not assert that all 12 attempted compilation, or silently assert an observed 3-failed/9-not-run breakdown either.

**Evidence:** N8 lines 59 and 285 say all runs failed compilation; `1ace642:src/exam_baseline/benchmarks/rag_ablation.py:501`, `:588`, `:1124` distinguish the paths.

**Replace the whole table row with:**

> | Luồng có/không RAG hoàn tất tới đâu? | N8 báo 3/12 lượt tới TEX cuối và không có PDF biên dịch thành công được ghi nhận; báo cáo nêu lỗi môi trường TeX | 12 lượt hoàn tất thành PDF in được hoặc được giáo viên duyệt |

**Add to the notes:**

> N8 viết compile_failed cho mọi lượt, nhưng harness phân biệt lượt thất bại trước đầu ra cuối là not_run. Chưa mở receipt để đối chiếu trạng thái biên dịch của từng lượt; chỉ dùng kết luận không có PDF thành công được báo cáo.

### E3 — Medium: repair falls back to Solver even without an explicit Solver attribution

**Draft:** slide 14, lines 340–344: “nếu chỉ quy cho Solver thì …”; “chọn nhánh Composer hoặc Solver”.

**Finding — confirmed incomplete routing rule.** The repair target set includes non-matching/ambiguous comparisons as well as item-specific Reviewer issues. The controller chooses Composer only if an issue explicitly has `target="composer"`; all remaining targets go to Solver, including `target="unknown"` or an unmatched answer without an attributed item issue. “Only when attributed to Solver” describes a narrower mechanism than the code implements. Routing is a conservative policy, not proof that Solver caused the defect.

**Evidence:** `dda6666:src/exam_baseline/thpt/repairs.py:16` through the target selection at line 28; Reviewer permits unknown attribution in `thpt/agents.py:1425`.

**Replace the decision paragraph with:**

> Với mỗi ID có kết quả đối chiếu chưa khớp/chưa rõ hoặc có lỗi theo câu: nếu có lỗi được quy rõ cho Composer, hệ thống sửa câu, vẽ lại nếu cần và giải độc lập lại. Nếu không có quy trách nhiệm Composer, hệ thống giữ câu và cho Solver giải lại; nhánh này gồm cả trường hợp chưa rõ tác nhân. Composer được ưu tiên khi một câu có cả hai loại lỗi. Các câu ngoài danh sách sửa được giữ nguyên. Việc chọn nhánh không tự chứng minh nguyên nhân lỗi.

### E4 — Medium: 33 synthesized-topic findings are not 33 distinct topics

**Draft:** slide 06, line 174: “33 chủ đề được tổng hợp, 33 mục tiêu mặc định chưa được duyệt”.

**Finding — confirmed counting-unit problem.** The receipt counts warning records: 33 `topic_synthesized` and 33 `unapproved_default_target`. It does not count distinct topic identities. The fixture assigns the same topic text “Đạo hàm” to synthesized cells. Avoid converting per-cell findings into a diversity count. Also retain that both groups of warnings occur in one synthetic smoke.

**Evidence:** N4 receipt `gaps.codes`; `dda6666:scripts/smoke_mas.py:30` assigns the same topic in every synthesis result.

**Replace the smoke sentence with:**

> Smoke N4 trả 34 ô, ready kèm 66 bản ghi cảnh báo không chặn: 33 cảnh báo ô được tổng hợp chủ đề và 33 cảnh báo mục tiêu mặc định chưa được duyệt. Đây là số cảnh báo theo ô, không phải 33 chủ đề khác nhau; callback dùng dữ liệu định sẵn.

### E5 — Medium: token recording is conditional on available provider usage

**Draft:** slide 11, line 278: “với mỗi lần gọi được ghi nhận … lưu nhãn model, token và thời gian”.

**Finding — confirmed overstatement of measurement completeness.** N7 itself reports lower bounds for sequential token totals. The call summarizer accepts missing usage and marks the estimate incomplete; the live-chat timeout also has unavailable usage. A recorded call does not guarantee a known token count or a complete bill.

**Evidence:** N7 §3.1 sequential rows `≥126,372`/`≥144,887`; `dda6666:src/exam_baseline/thpt/metrics.py:14`, especially lines 23–29 and 49–56; N9 live-chat timeout row and line 36.

**Replace the sample sentence with:**

> `Bộ đo | với mỗi lần gọi được ghi nhận | lưu | thông tin model, thời gian và token khi provider cung cấp; phần thiếu vẫn được ghi là chưa biết.`

**Add to the evidence note:**

> Usage thiếu làm tổng token chỉ là phần đã biết hoặc cận dưới. Giá quy đổi là ước tính tham chiếu, chưa phải chi phí thực trả của một đề được giáo viên duyệt.

The existing warning about proxy model identities and market prices is correct and should stay.

### E6 — Medium: time values need the per-exam average and measurement boundary

**Draft:** slide 15, lines 372–375: column “Thời gian trước → sau” beside question totals over 66 items.

**Finding — confirmed missing unit-of-aggregation qualification; the values themselves match N7.** These are mean seconds per 22-question run, averaged over three runs per configuration. They are not total seconds for all 66 questions, per-question latency, summed API latency, or a teacher-approved end-to-end workflow. N7 includes final PDF compilation and accumulated active runtime before seed-101 checkpoint continuation; it excludes test preparation, scoring and code fixes. It does not establish elapsed calendar time across the interruption.

**Evidence:** N7 §3.1 (“Giây TB / lượt”), §4 and §5.1; source stores accumulated execution time in `dda6666:src/exam_baseline/thpt/orchestrator.py:309`.

**Replace the table with:**

> | Cấu hình | Đúng theo báo cáo N7, trước sửa | Đúng theo báo cáo N7, sau tối đa một lượt sửa | Giây/lượt 22 câu, trung bình của 3 lượt, trước → sau |
> | --- | ---: | ---: | ---: |
> | Tuần tự | 55/66 | 65/66 | 182,6 → 223,8 |
> | Song song | 63/66 | 65/66 | 148,4 → 186,2 |

**Add immediately below it:**

> Thời gian theo cách đo của N7 gồm xử lý model và biên dịch PDF, chưa gồm giáo viên xem/sửa/duyệt. Hai lượt mang nhãn 101 hoàn tất sau tiếp tục checkpoint; số giây đã cộng phần thực thi trước lần dừng. Các độ phân tán được N7 báo tương ứng là ±11,9 → ±38,7 giây và ±26,8 → ±28,1 giây. Không coi đây là sáu lượt mới đều thành công ngay lần đầu.

### E7 — Medium: filtering RAG by slot does not semantically filter every uploaded reference

**Draft:** slide 07, lines 184–188: Composer receives “nguồn của phần và các câu đang soạn”; “nguồn đã lọc cho phần đó”.

**Finding — confirmed scope qualification.** Matching RAG text is selected by the current part’s slots. Supplemental references are filtered by an explicit `[THPT_PART:…]` tag; untagged reference text remains in every part’s packet. The code does not establish that every uploaded document has been semantically reduced to only that part’s content.

**Evidence:** `dda6666:src/exam_baseline/thpt/agents.py:677` through line 690. This distinction is compatible with N2’s context table but absent from the draft’s shorter account.

**Replace the Composer-context sentence with:**

> Composer nhận RAG của các slot thuộc phần đang soạn. Tài liệu tham khảo có nhãn phần được lọc theo nhãn; tài liệu chung không có nhãn vẫn có thể đi tới mọi phần. Đây là lọc gói dữ liệu theo cấu trúc, chưa phải bằng chứng mọi đoạn văn đều đã được kiểm đúng phạm vi.

## Evidence gaps and refinements, distinct from factual errors

### E8 — N7’s correctness labels and causal interpretation remain reported, not independently audited

**Draft:** slide 15, lines 366–381; slide 19, line 468.

N7 reports “Đúng”, per-question improvements and no regressions; the draft copies those results correctly and already admits that Windows receipts were not opened. However, the available N7 document does not establish the detailed grading procedure, label provenance, independent expert agreement, or P2 aggregation rule. Do not recast these scores as either independently verified expert accuracy or merely Solver agreement: neither relabeling is established by N7 alone. Three run labels are not proof of independent randomized model seeds; the original seed configuration was not available here.

**Recommended replacement for the slide-15 takeaway:**

> N7 báo số câu được ghi nhận đúng tăng 55→65/66 ở cấu hình tuần tự và 63→65/66 ở cấu hình song song sau sửa có mục tiêu, không ghi nhận câu thoái hóa trong sáu lượt cuối. Đây là kết quả trước/sau của bộ thử hẹp; receipt và cách gán nhãn đúng chưa được kiểm độc lập trong bài này. Không suy ra độ đúng tổng quát hoặc tác động riêng của một thay đổi kiến trúc trên người dùng mới.

Keep the existing historical-baseline warning. The 50/66 baseline is a historical reference; the v2 first-pass result is 1/3 seeds passing the stricter contract. It cannot be treated as a matched five-arm causal experiment or first-attempt reliability comparison.

### E9 — Eight upstream attempts describe the documented automated phase, not all later session usage

**Draft:** slide 17, line 423: four successful remote workflows among eight preserved calls, with one timeout.

The count is supported by N9’s observation table. Its complete partition is four successful remote workflows + one corrected product failure + two harness exclusions + one timeout = eight upstream attempts; two local successes used no upstream calls. The same file’s later follow-up says preserved session usage reached 12. The draft does not explicitly claim an 8-call session total, but should name the phase and avoid a selective success/failure tally. The successful recall also followed a catalog correction and reuse of the tuned sample; it is development evidence.

**Replace the live-evidence sentence with:**

> Pha tự động được ghi trong checkpoint live chat 27/11 giữ đủ 8 lần gọi upstream: 4 workflow remote thành công, 1 lỗi sản phẩm được sửa, 2 trường hợp loại khỏi nghiệm thu do harness mở nhầm chat và 1 timeout. Hai lượt local thành công không gọi model. Các cập nhật sau trong cùng tệp ghi usage phiên đã lên 12; số 8 chỉ thuộc pha được mô tả này. Pha đó không sinh, duyệt hoặc xuất đề thật và không đo độ chính xác ngữ nghĩa trên tập độc lập.

### E10 — Make E-R4’s run, retry and blind-judge boundaries explicit

**Draft:** slide 19, lines 469–476.

The 3/12 TEX completion and 6/9 failure attribution are correctly attributed to N8. Useful missing qualifications: 12 means two cases × three replicates × two RAG arms, not 12 provider calls; checkpoint continuation was allowed. All three completed jobs were `case_01`: two off and one on, leaving only one fully completed paired replicate. N8’s 252 returned questions are 10×22 + 2×16, not 12 complete 22-question exams. The judge is blind to the RAG arm, but is given Composer keys/solutions and uses the same reported model family; the harness combines final questions for completed jobs with revision-1 Composer questions for failed jobs. That is not an independent solver or a uniform final-output audit.

**Evidence:** N8 §1.2–1.3 and §5; `1ace642:src/exam_baseline/benchmarks/rag_ablation.py:1013`, `:1025`, `:1060`, `:640`, `:664`, `:698`.

**Replace the first two sentences of the evidence paragraph with:**

> E-R4 gồm 12 lượt sinh đề có gọi model, từ 2 bộ đề × 3 lần lặp × 2 nhánh; mỗi lượt có nhiều call và có thể tiếp tục checkpoint. N8 báo chỉ 3 lượt case_01 tới TEX cuối (2 không RAG, 1 có RAG), nên chỉ có 1 cặp hoàn tất ở cả hai nhánh. Đánh giá nội dung tự động dùng model cùng họ, mù nhãn RAG nhưng có khóa/lời giải Composer; nó không phải chuẩn vàng chuyên gia hay phép giải độc lập. Tập 252 câu còn trộn đầu ra cuối với câu Composer của lượt thất bại, không phải 12 đề hoàn chỉnh.

**Keep the failure statement, with its attribution:**

> Trong 9 lượt thất bại, báo cáo quy 6 lượt cho hợp đồng Solver P3 về đơn vị hoặc dấu %. Đây là phân loại lỗi được báo cáo, không chứng minh RAG không ảnh hưởng tới các tầng hoặc chỉ số khác.

### E11 — Small internal count inconsistencies

These are diagram/editorial counts, not experimental results, but should be corrected before deck assembly.

| Draft location | Issue | Exact replacement |
| --- | --- | --- |
| Slide 04, line 128, “Dải năm bước” | Line 116 enumerates six stages | “Dải sáu bước theo chuỗi ở trên; dấu cảnh báo đi cùng dữ liệu thay vì biến mất sau bước đọc.” |
| Slide 17, line 421, “Bốn lượt” | The synthetic example at line 419 enumerates three turns | “Ba lượt hội thoại minh họa, kèm tình huống đổi workspace và một kết quả muộn bị chặn.” |
| Assembly note 3, line 508, “hai seed 101” | There is one label 101 used once per configuration, not two distinct seeds | “hai lượt mang nhãn 101 (một lượt mỗi cấu hình) hoàn tất sau tiếp tục checkpoint” |

## Numerical audit ledger

“Matches report” below is deliberately weaker than independently verified measurement.

| Claim in draft | Check and disposition |
| --- | --- |
| 20 content slides; 18–22 proposed minutes | Exactly slide 01–20. Timing is explicitly editorial; no empirical duration claim. |
| Four CT pillars; three subproblems | Matches N5’s structure. The mapping to current ASTRA components is the author’s analysis, as labeled. |
| Grade 12, 90-minute/22-question Math frame; hypothetical 45 minutes | `dda6666:src/exam_baseline/ui/contracts.py:26` fixes grade 12, duration 90, count 22. The 45-minute case is illustrative; flexible adaptation is not implemented by the fixed-frame contract. |
| 12 P1 + 4 P2 + 6 P3 = 22 slots | Matches `thpt/models.py:23` and Request validation. |
| Four a–d statements per P2; 12 + 4×4 + 6 = 34 cells | Correct. A question and an answer-unit/cell are different counting units. The 66-question benchmark denominator must not be renamed 66 statement-level decisions. |
| Smoke: 34 cells, ready, 66 warnings = 33+33 | Matches the JSON receipt. Warning records are not distinct topics; E4 applies. One resolver and six synthesis callbacks appear in this fixture only; the draft correctly avoids a universal model-call count. |
| E-R2: 40 cases; 0.4570 → 0.9032 | Values match N8. There are 32 positive/8 gap cases and 31 defined curriculum-precision values; E1 applies. |
| Mutation: a∈{1,2,3,4,5}; f(x)=ax²; f′(2)=4a | Arithmetic correct. Options a, 2a, 4a and 8a are distinct for these nonzero a. At a=2, key=8; at a=3, key=12. Synthetic proposed family, not a measured feature. |
| Tangent at x=1: y=2ax−a | Correct: f(1)=a and f′(1)=2a. It assesses a different objective from evaluating f′(2). |
| Proxy labels Haiku 4.5/5.5 and Sonnet 4.6; two Sonnet failures; two preflight cases | Matches N8 §1.3. Version strings are reported proxy identifiers. No independent upstream identity or general model ranking was verified. |
| 21 synthetic tests across three files | Matches N4 receipt and delivery notes. Source inspection confirms a sentinel Solver-boundary test and student-view projection. All 21 must not be described as 21 independent leakage attacks. Tests were not rerun in this audit. |
| Default Composer concurrency 1, allowed 1–3; benchmark parallel=3 | Matches `dda6666:src/exam_baseline/thpt/models.py:48`, orchestrator semaphore and N7. This bounds Composer calls, not all concurrent Solver/Illustrator calls. |
| At most one content-repair pass; Reviewer once | Supported for focal streamed Math workflow by `orchestrator.py:539`, `:622` and `agents.py:488`. Schema attempts, transport retries and later checkpoint invocations are separate mechanisms, as the draft says. |
| Three N7 labels 101/202/303 × 22 = 66/configuration | Matches N7. These are question instances across three exam runs; not 66 independent teacher tasks. |
| Sequence 55→65/66; parallel 63→65/66 | Matches N7 §3.1 and sum of §3.2 per-run scores. Gains are +10 and +2, respectively. Final totals are 130/132 across both configurations, with two errors; do not present 132 independent question families. |
| 65/66 ≈98.5%; one residual unflagged error per configuration | Arithmetic correct (98.4848…%). N7 reports 0/1 wrong questions flagged in both final configurations. False positives still differ: two sequential, zero parallel; the draft does not wrongly claim zero false alarms in both. |
| 182.6→223.8 s; 148.4→186.2 s | Matches reported per-run means. Rounded final per-run rows average 223.7667 and 186.1667 seconds. E6 applies. |
| No regression across six final runs | Matches N7’s reported zero count. It is not a general non-regression guarantee. |
| Two seed-101 runs resumed; historical baseline 50/66; stricter baseline passed 1/3 | Matches N7 §§3.1, 3.2, 5.1. Do not erase checkpoint recovery when discussing reliability. |
| Live chat: four remote successes, eight upstream attempts, one timeout | Matches the automated phase; full partition and later session usage require E9’s clarification. |
| 197 offline records/scenarios | 153 semantics + 21 workflow scenarios + 23 adversarial fixtures =197. The workflows contain 28 turns. `offline-results.json` has upstreamAttempts=0 and modelMetrics=null. This is not 197 free-language model successes. |
| E-R4: 3/12 reach final TEX | Matches N8: 2/6 off, 1/6 on; 9 failures. It is not 3/12 approved papers or printed PDFs, nor 12 total upstream calls. |
| E-R4: 6/9 failures attributed to Solver P3 | Matches N8 §5.1. It is 66.7% of failures and 50% of all scheduled jobs, not 6/12 RAG-only failures or a proof of total causal independence from RAG. |
| E-R4: all PDFs compile_failed | Conflict between N8 prose and harness; E2 applies. |
| r1 approval cannot authorize changed r2 | Supported by approval revision/content-hash checks and edit invalidation. r1/r2 are synthetic explanatory labels. |
| 66/3 and 22 are equal-valued options | Arithmetic correct and explicitly reported as the sequential seed-101 residual defect in N7 §5.2. The proposed broader value-uniqueness gate is future work. |
| ≥95% and about VND 2,000/exam | Correctly retained as goals. N5’s final caveat and `1ace642:docs/reports/ASTRA_Trial_and_Success_Report.md:462` support that status. |

The draft contains no measured numerical token total or actual billed cost. Its proposed mutation/augmentation comparison lists token/time metrics to collect later. E5 concerns the completeness implied by the logging sentence, not a miscopied token total.

## Git status, implementation and proposal audit

| Claim / source | Result at the pinned snapshot |
| --- | --- |
| Core `dda6666`, frontend refresh `1ace642` | Confirmed parent relationship. Diff contains frontend/chat/library work and a smoke script; core backend, RAG, planner integration, lifecycle and export code are unchanged in this delta. |
| PR #88/#89/#90 remain separate integration layers | Exact tips `3220e4e3b0cafe91fad1aa007cdfc179421169e0`, `9021fcae05464e9972c45f4b29762aaa5f20d4eb`, `3bdf3298bd0482726ce8e477b44ca6f9a5490625` are not ancestors of `1ace642`. Source inspection supports the adapter/confirmed-intake/UI responsibilities. OPEN is the recorded 30-Nov GitHub snapshot, not newly verified current status. |
| PR #91 merged; chat-opened PDF can count toward UI preview state | Its inspected tip `8f69b3e8221c62cc35852f878b2a39138ac4790b` is an ancestor of `1ace642`, whose merge message names #91. `App.tsx:759` removes the chat/manual distinction. Source evidence only. |
| Main UI does not call `prepare_plan` | Confirmed no `prepare_plan`/`prepare_thpt_plan`/`mas_planning` call in pinned UI/API/frontend source. MAS public package/smoke is separate from the main document-upload/reference path. The draft keeps this boundary correctly. |
| MAS internal ingest and ready/blocked behavior | N6 documents the behavior; compiled internals were not line-audited. `ready` may retain source warnings. Neither ready nor the fixture is teacher approval or full multimodal acceptance. |
| Slot/cell projection on #88 | `_project_slots` keeps exact P2 addresses and statement levels, joining question-level topics/requirements. Rich cells remain context. The draft does not falsely claim a native independently retrieved slot per statement. |
| Blind Solver boundary | `rendering.py:102` projects fresh student fields; `repairs.py:47` excludes Writer and Reviewer answers from Solver-only repair, retaining its own prior solve. Source/sentinel evidence supports field isolation, not absence of semantic hints. |
| Repair and streamed section scheduling on main | `635d98f`, `1984553` and `3cd28cd` are ancestors of `1ace642`. They support source implementation, not new live quality evidence. E3 completes the routing description. |
| Approval/export gate | `ui/jobs.py:2004` checks revision/hash/source, and `:2331` checks current approval before UI-route export. API approval does not require opened preview; PDF export requires ready preview. The draft states these limits correctly and scopes away generic API artifact access. |
| Mutation, augmentation and new uniqueness checks | Proposed status is correct. N5 still lists diversity directions as open. No complete mutation system or three-arm diversity benchmark is evidenced by the cited material. |
| Model-selection decision log | `1ace642:docs/DECISIONS.md` still says no decisions recorded. The draft appropriately reports trial choices without inventing a formal settled decision. |
| Semantic architecture vs dated deployment claims | Main source supports local routing → semantic frame → guarded handlers/receipts. Older `SEMANTIC_WORKFLOWS.md` says live acceptance was unverified; later `LIVE_CHAT_RESULTS.md` supplies limited Chat evidence. Neither supports a current production-readiness claim or live academic generation. The draft correctly avoids importing the older deployment sentence as current state. |

N10 dates checked: `b6f0f77` (document intake) and `6cf1255` (MAS flow documentation) are 27 November; `1984553` (section scheduling) is 28 November; `635d98f` (targeted repair) is 29 November; `dda6666` and `1ace642` are 30 November. N7 report commit `e1d7af2` and N8 report commit `83c2263` are both 29 November. No mismatch with the dates actually assigned in the draft.

## Causal-inference and benchmark-boundary audit

| Inference in the draft | Assessment and wording boundary |
| --- | --- |
| CT produced decomposition, slots, role boundaries and version checks | Legitimate analytical mapping, not measured project-process causation. The draft labels it as the author’s analysis and teacher-habit claims as design hypotheses. Keep those labels. |
| Splitting intake helps preserve missing-read evidence | Supported as documented design intent. It does not establish successful scanned-PDF/DOCX reading through the main UI. Slide 04 already says that. |
| Topic packs improve retrieval | N8 reports a stronger curriculum-prefix metric for one full retrieval configuration on its fixed suite. E1 supplies its actual denominator. Different context representations/amounts are part of that configuration; do not turn the result into independent academic correctness or an isolated universal benefit of packaging. |
| Parallel scheduling reduces avoidable waiting | Source proves that parts may overlap; N7 reports lower mean runtime for the measured parallel configuration. It does not guarantee a latency reduction under every provider, quota or workload. Slide 13’s “có thể” and its summed-latency warning are appropriate. |
| Targeted repair improves correctness | Supported as N7’s reported paired before/after result in these runs. E8 keeps grading provenance and generalization limits visible. Do not attribute all differences between historical v1/v2 to repair alone: model and other contracts changed too. |
| Sonnet did not fix the two smoke contract failures | Supported as a narrow observation in N8. It does not establish Sonnet/Haiku mathematical superiority, a general best-model choice or current prices; the draft already avoids these inferences. |
| RAG caused the E-R4 content gains or did not cause failures | The draft largely avoids these claims. Keep the sparse completion, same-family judge, mixed-stage sample and failure attribution qualifications in E10. A configured temperature of zero is not a deterministic model-seed or independent-replication guarantee. |
| 197 offline cases establish language understanding | Explicitly rejected by the draft and source. The harness validates oracle frames/resolution, with zero inference. The small tuned live phase does not replace independent NLU evaluation. |
| Hash/revision/preview checks certify a good exam | Explicitly rejected by the draft. They establish version/source binding, not semantic correctness, successful human inspection or layout quality. |
| Mutation or augmentation improves diversity | Correctly proposed, without measurements. Mathematical validity of the toy family is not evidence of runtime support or diversity gains. |

## Problems in the source reports that should not be imported into slides

1. **N7’s marginal timing summary is internally inconsistent.** Section 2 says +40.3 seconds sequential and +36.8 parallel. Its §3.1 displayed end-to-end means imply 223.8−182.6=41.2 and 186.2−148.4=37.8 seconds. The draft copies the actual table means, not these conflicting deltas. Keep those means with E6’s labels; do not add a marginal-seconds claim until raw timing definitions/receipts are reconciled.
2. **N7’s sequential token totals are lower bounds.** Do not convert `≥126,372` and `≥144,887` into exact full usage, a known exact difference or billed cost. Parallel means of 139,002/161,344 are also reported totals, not independently verified invoice data. No token number needs adding to the draft.
3. **N8’s “all compile_failed” conflicts with its own harness.** E2 supplies wording that preserves the reported lack of PDF success without inventing per-run execution evidence.
4. **N8’s blinded quality results are not independent gold labels.** Its own warning and the judge payload show same-family scoring with Composer answers/solutions. “Blind” refers to the arm, not to hiding the answer key from the judge. Its RAG replicate labels 101/202/303 are not Anthropic model seeds: the harness sets `seed=None` for that provider.

## Coverage by slide

| Slides | Audit result |
| --- | --- |
| 01–03 | Problem framing and CT analysis supported; synthetic examples and focal THPT Math scope clearly labeled. No numerical mismatch. |
| 04 | Documented MAS/compiled-source/main-UI boundaries supported; fix the six-stage diagram count (E11). |
| 05 | Missing-information/confirmation framing supported; fixed 90-minute/22-question constraint and hypothetical 45-minute conflict are appropriately separated from adaptive behavior. |
| 06 | Slot/cell arithmetic and ready-with-warnings supported; use warning-record units (E4). |
| 07 | Correct reported numeric values; correct the metric denominator/name (E1) and qualify reference filtering (E7). |
| 08–10 | Diversity definition and toy mathematics sound within their proposed scope; no completed mutation/augmentation experiment claimed. |
| 11 | Exploratory model choices accurately reported; qualify token completeness (E5). |
| 12 | Role/context and Solver projection supported; synthetic tests do not establish semantic secrecy, as stated. |
| 13 | Scheduling/concurrency supported for streamed Math; no universal runtime or other-format claim. |
| 14 | One repair pass and one Reviewer call supported; include the default-to-Solver route (E3). |
| 15 | Scores and displayed times match N7; make time aggregation explicit (E6), keep label/causal evidence limits (E8). |
| 16 | Semantic-frame/guarded execution and metadata-only intake context supported; no universal live-understanding claim. |
| 17 | Workspace/confirmation design supported; name the live phase (E9) and fix the synthetic turn count (E11). |
| 18 | Current-revision export/approval and chat-preview delta supported; API preview-opening limitation correctly stated. |
| 19 | TEX completion and offline-oracle distinction supported; resolve the PDF status conflict (E2) and add precise E-R4 boundaries (E10). |
| 20 | Residual duplicate-value example matches N7; future uniqueness/replay/independent-label work remains proposed. |

This audit does not certify the academic quality of ASTRA’s generated exams or the original experimental receipts. It establishes source consistency and gives the exact wording needed where the current draft exceeds, compresses or ambiguously names that evidence.
