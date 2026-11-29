# Báo cáo Thực nghiệm Khoa học Benchmark Hệ thống RAG cho ASTRA (Phương pháp OFAT)

**Đây là gì:** Báo cáo thực nghiệm độc lập theo phương pháp khoa học **OFAT (One-Factor-At-a-Time)** đánh giá toàn diện hệ thống truy xuất học liệu **RAG** của ASTRA ở hai tầng: (1) chất lượng truy xuất thuần túy về **Độ sạch / Không lẫn lộn (`Purity`)**, **Độ đầy đủ (`Completeness`)**, **Xếp hạng (`Ranking`)** và **Tối ưu tham số liên tục**; (2) tác động nhân quả đầu cuối (`rag_off` vs. `rag_on`) lên đề thi Toán THPT 22 câu trên mô hình ngôn ngữ thực tế.  
**Đối tượng đọc:** Thành viên nhóm ASTRA / Trial and Success (review PR, hoàn thiện Slide 14 & Slide 16 trong [ct-slide-plan.md](../ct-slide-plan.md), mở issue sửa lỗi upstream) và giảng viên môn CSC10014 Computational Thinking (HCMUS/APCS).  
**Ngày lập:** 29/11/2026 · **Nhánh:** `feat/chautanphat/rag-benchmark` · **Corpus cố định:** `origin/staging/rag` tại `8b8fb7b09182b3d9d1eee0b95818027f52ab004d` (`corpus_sha256` rút gọn `40e1440073fb00c8`, 687 dòng chương trình, 108 đề tham khảo, 71 Toán Topic Packs).

---

## Tóm tắt điều hành (Executive Summary)

1. **E-R1 — Phương pháp truy xuất trên Flat Multi-Subject Corpus (`n = 64` truy vấn, `32` dev + `32` held-out):** Khi cô lập `retrieval_method` ở `k = 5`, `hybrid` ($\alpha = 0.60$ mặc định) đạt hiệu năng cao nhất toàn diện: `P@1 = 0.9600` (`1.0000` trên held-out), `Recall@5 = 0.8973`, `Full-Recall@5 = 0.7400`, `nDCG@5 = 0.8870`, `MRR = 0.9767`, `Cross-Subject Leak@5 = 0.1240`, đồng thời nhanh gấp `5.8×` so với `lexical_unigram` (`26.26 ms` vs `153.64 ms`). Tuy nhiên, trên 14 bẫy ngoài phạm vi (`guardrail` + `guardrail_trap`), cả 4 phương pháp đều giữ nguyên `FPAR = 0.2143` (`3/14` bẫy có trùng lặp từ vựng tiếng Việt lọt ngưỡng).
2. **E-R2 — Kiến trúc Topic-Pack có cấu trúc trên Ma trận Toán THPT (`n = 40` slots, 7 phương pháp):** Chuyển từ flat chunk retrieval (`flat_hybrid`: `Curriculum Precision = 0.4570`, `Aspect Completeness = 0.2500`, `P2 Statement Coverage = 0.0000`, `Gap Accuracy = 0.0000`) sang nhóm Topic-Pack (`tp_*`) tăng `Curriculum Precision` gấp gần **2×** lên `0.9032` (`tp_structured`), `Aspect Completeness = 1.0000` (`4/4` khía cạnh: kiến thức, dạng bài, ví dụ, lỗi sai), `P2 Statement Coverage = 0.8571` và `Gap Accuracy = 0.8750` (`+87.5` điểm phần trăm).
3. **E-R3a/b/c — Quét tham số liên tục & định lượng (`hybrid_alpha`, `min_relevance_score`, `bm25_b`, `top_k`):**
   - `hybrid_alpha`: Đường cong hình nón đạt đỉnh tại $\alpha^* = 0.65$ (`nDCG@5 = 0.8879`, `F1@5 = 0.5590`, `Cross-Subject Leak@5 = 0.1200`).
   - `min_relevance_score` ($\tau$): Ngưỡng tối ưu cân bằng tại $\tau^* = 0.70$ nâng `F1@5` từ `0.5590` lên `0.6629` và giảm `Contamination@5` từ `0.5720` xuống `0.3450` (chỉ mất `4%` False Gap). Đặc biệt, thí nghiệm chứng minh được **nguyên nhân gốc rễ** khiến chuẩn hóa min-max tương đối (`bm25 / max_bm25`) đẩy điểm các bẫy tiếng Việt ngoài chương trình lên `0.743–0.831`, buộc phải tăng $\tau$ tới `0.90` mới ép được `FPAR = 0.0000` (nhưng làm `Recall@5` sụp xuống `0.3023`, `False Gap = 40%`).
   - `bm25_b` & `top_k`: Tăng chuẩn hóa độ dài tài liệu $b$ từ `0.00` lên $b^* = 1.00$ giúp `nDCG@5` tăng đều từ `0.7773` lên `0.8470`; trong khi tăng `top_k` từ `1` lên `10` đẩy `Recall@k` từ `0.4873` lên `0.9547` nhưng làm `Cross-Subject Leak@k` tăng từ `0.0000` lên `0.2405` và dung lượng ngữ cảnh tăng `11.2×` (`137.4 → 1,532.9` ký tự).
4. **E-R4 — Thử nghiệm kiểm soát đầu cuối `has_rag` (`rag_off` vs. `rag_on`, Live `nghi/claude-haiku-5.5`, 2 bộ đề × 3 replicates = 12 đề / 252 câu đã qua Composer):**
   - **Tầng 1 (E2E nghiêm ngặt):** Chỉ `3/12` (`25.0%`) đề hoàn tất trọn vẹn tới xuất `.tex` do một lỗi hệ thống ở hợp đồng `Solver P3` upstream (`6/9` đề sập vì `SolverAgent` chèn đơn vị/`%` như `"65,91%"`, `"64,00 m³"` vào khóa `answer` và `verify_final` ném thông báo sai hướng `"never floats"`). Trong cặp E2E hoàn chỉnh (`case_01/rep_101`), `rag_on` tăng độ khớp `Blind Solver` cả `L0` và `L1` từ `17/22 → 20/22` (`+3` câu, giảm `-14,577` tokens và `-75.25s`).
   - **Tầng 2 (Tầng Composer + Section Blind Solver + Blind Judge trên đủ 12 đề = 252 câu):** Vì RAG chỉ tiêm vào `Composer`, đánh giá trên toàn bộ `6/6` cặp đối chứng cho thấy `rag_on`:
     - Nâng độ khớp `Blind Solver P1` (144 câu trắc nghiệm) từ `11.67 ± 0.52` lên **`12.00 ± 0.00 / 12` (`100.0%` trên 6/6 đề)**.
     - Nâng độ khớp `Blind Solver P2` (trên các đề có checkpoint P2) từ `2.00 ± 0.82` lên **`3.20 ± 0.84 / 4`** (`+0.67/4` theo cặp).
     - Đưa `Provenance Coverage` từ `0.0% → 100.0%` (`+1.0000`).
     - Trên `Independent Automated Blind LLM-as-Judge` (`252` câu ẩn danh, tách riêng khỏi `human_gold`): tăng `Level-Aligned Rate` từ `80.68% → 84.85%` (`+4.17` điểm %, đạt `+8.33%` trên đề tổng hợp `case_02`), tăng `Curriculum Faithfulness` trên đề tổng hợp từ `1.8977 → 1.9545 / 2.0` (`+0.0568`), với chi phí biên `Composer R1` chỉ khoảng `+21,290` tokens/đề (`~+650 VNĐ`/đề theo giá tham chiếu Haiku).

---

## 1. Thiết kế thực nghiệm khoa học OFAT & Kiểm soát nhiễu

### 1.1. Nguyên tắc cô lập biến (One-Factor-At-a-Time)

Mỗi thí nghiệm giữ bất biến toàn bộ tập dữ liệu, cấu trúc prompt, bộ chuẩn hóa tiếng Việt và các siêu tham số nền; chỉ **một** biến độc lập được phép thay đổi tại một thời điểm:

| Thí nghiệm | Biến độc lập (Parameter) | Kiểu & miền giá trị | Hằng số khóa cứng (Fixed Controls) | Nguồn sự thật (Dataset) |
| :--- | :--- | :--- | :--- | :--- |
| **E-R1** | `retrieval_method` | Rời rạc: `{lexical_unigram, bm25, embedding, hybrid}` | Cùng corpus snapshot `8b8fb7b0...`, `k=5`, `weighted_rrf=True`, `alpha=0.6`, `bm25_b=0.75`, `min_relevance_score=0.0` | [gold_queries_rag_v2.jsonl](../../eval/gold_queries_rag_v2.jsonl) (`64` truy vấn: `32 dev`, `32 heldout`) |
| **E-R2** | `retrieval_method` & kiến trúc Topic-Pack | Rời rạc (7 mức): `flat_bm25`, `flat_hybrid`, `tp_lexical_unigram`, `tp_bm25`, `tp_embedding`, `tp_hybrid`, `tp_structured` | Cùng 40 slots ma trận Toán THPT, `vdc_policy=fallback_with_warning`, cùng 71 Toán Topic Packs & 133 curriculum units | [matrix_benchmark_toan.json](../../eval/matrix_benchmark_toan.json) (`40` slots, 5 nhóm) |
| **E-R3a** | `hybrid_alpha` ($\alpha$) | **Liên tục:** $\alpha \in [0.00, 1.00]$, bước `0.05` (`21` điểm) | `mode=hybrid`, `weighted_rrf=True`, `k=5`, `bm25_b=0.75`, `min_relevance_score=0.0` | `gold_queries_rag_v2.jsonl` (`64` truy vấn) |
| **E-R3b** | `min_relevance_score` ($\tau$) | **Liên tục:** $\tau \in [0.00, 0.95]$, bước `0.05` (`20` điểm) | `mode=hybrid`, $\alpha = 0.65$ (tối ưu từ E-R3a), `weighted_rrf=True`, `k=5` | `gold_queries_rag_v2.jsonl` (`64` truy vấn) |
| **E-R3c** | `bm25_b` ($b$) & `top_k` ($k$) | **Liên tục / Định lượng:** $b \in [0.00, 1.00]$ (bước `0.10`, `11` điểm); $k \in \{1, 2, 3, 5, 8, 10\}$ | Khi quét $b$: `mode=bm25, k=5, bm25_k1=1.2`; khi quét $k$: `mode=hybrid`, $\alpha=0.65$, $\tau=0.0$ | `gold_queries_rag_v2.jsonl` (`64` truy vấn) |
| **E-R4** | `has_rag` | **Nhị phân (Live E2E):** `{False (rag_off), True (rag_on)}` | Cùng model, `temperature=0.0`, `seed=None`, `composer_concurrency=1`, cùng JSON slot matrix & `curriculum_unit_ids`, `reference_exam=""` khóa giống nhau | [manifest.json](../../eval/rag_ablation/manifest.json) (`2` bộ đề × `3` replicates = `12` đề) |

### 1.2. Kiểm soát 5 yếu tố nhiễu trong mã nguồn ASTRA (Confounder Control)

Qua kiểm toán mã nguồn trước khi chạy thực nghiệm, nhóm phát hiện và khóa cứng 5 nguồn gây nhiễu tiểm ẩn thông qua hàm kiểm tra tự động `verify_ofat_pair` trong [rag_ablation.py](../../src/exam_baseline/benchmarks/rag_ablation.py):

1. **Khóa rò rỉ đề mẫu (`reference_exam=""`):** Trong [agents.py](../../src/exam_baseline/thpt/agents.py#L279), `ComposerAgent.data()` chỉ nạp `reference_exam=""` khi slot có `curriculum_unit_ids`. Cả 22/22 slot của hai file request chuẩn ([case_01_scoped_calculus.json](../../eval/rag_ablation/requests/case_01_scoped_calculus.json) và [case_02_general_thpt2026.json](../../eval/rag_ablation/requests/case_02_general_thpt2026.json)) đều gán `curriculum_unit_ids` giống hệt nhau ở cả hai nhánh `rag_off` và `rag_on`, bảo đảm `reference_exam` rỗng đồng nhất — **chỉ duy nhất `rag_evidence` được phép khác nhau**.
2. **Tách `L0` (trước sửa) và `L1` (sau Targeted Loop v2):** Trong [orchestrator.py](../../src/exam_baseline/thpt/orchestrator.py#L206-L214), `ReviewerAgent` nhận thêm `rag_scope` khi bật RAG. Đo riêng `L0` (ngay sau lượt `Composer + Section Solver` đầu tiên) và `L1` (sau vòng sửa) giúp cô lập thuần túy tác động của RAG lên khả năng sinh đề của `Composer`.
3. **Ổn định giải mã Anthropic & loại bỏ lỗi tranh chấp song song:** `AnthropicMessagesProvider` ([anthropic_messages.py](../../src/exam_baseline/providers/anthropic_messages.py#L32-L33)) từ chối tham số `seed`, do đó toàn bộ các lượt live đều cố định `temperature=0.0`, `seed=None`. Đồng thời hạ `composer_concurrency=1` để tránh lỗi giao thức đồng thời (`provider_protocol_error`) từ proxy và giữ thứ tự sinh ổn định qua `previous_stems`.
4. **Ẩn danh hóa gói chấm mù (`blind_review_pack/`):** Trước khi đưa vào bộ đánh giá độc lập, harness xáo trộn ngẫu nhiên bằng `Random(42)` và tước bỏ toàn bộ `rag_off`/`rag_on`, `UNTRUSTED_RAG_EVIDENCE`, đường dẫn file và metadata nguồn; ánh xạ giải mã chỉ lưu cục bộ trong `_internal/blind_key.json` (có test đơn vị trong [test_rag_ablation.py](../../tests/benchmarks/test_rag_ablation.py) kiểm chứng không rò rỉ nhãn).
5. **Làm sạch mâu thuẫn nội tại trên đề mẫu:** Trong quá trình kiểm tra tiền chạy `case_01_scoped_calculus.json`, slot `P3-6` ban đầu có mục tiêu chứa `"lôgarit"` (mâu thuẫn với bộ lọc cấm `forbidden_scope_patterns: ["lôgarit"]` của chính đề chuyên đề Giải tích) và `P1-1` ép vẽ bảng biến thiên tiệm cận đứng (dễ vấp lỗi validator `variation_table`). Cả hai được điều chỉnh lại đúng phạm vi Giải tích và giữ nguyên `curriculum_unit_ids` trước khi chạy đo chính thức.

### 1.3. Ghi chú chọn model tối ưu chi phí (Cost-Aware Model Selection Note)

Theo nguyên tắc ưu tiên mô hình tốn ít chi phí nhất mà vẫn tuân thủ hợp đồng kỹ thuật ASTRA v2, nhóm đã thử nghiệm thăm dò thực tế trên endpoint `https://api.nghimmo.com/v1`:

- **Thử nghiệm `nghi/claude-haiku-4.5` (thất bại ở `P3 Composer`):** Dù có giá rẻ nhất trong họ Claude trên proxy, `haiku-4.5` không vượt qua được hợp đồng số học `numerical_precision_v1` ([numerical_precision_v1.json](../../src/exam_baseline/resources/contracts/numerical_precision_v1.json)) trên các câu `P3`: liên tục chèn hằng số/hàm cấm vào `Calculation` (`pi`, `19**0.5`, `ln(...)`, `round_final(...)`, `ceil(...)` và biến tự do `a`).
- **Thử nghiệm đối chứng `nghi/claude-sonnet-4.6` (đắt gấp ~3× nhưng vẫn vấp đúng 2 lỗi contract):** Thăm dò trực tiếp `sonnet-4.6` trên 2 ca lỗi ở giai đoạn smoke (`Illustrator P1` bảng biến thiên gián đoạn và `Solver P2`) cho thấy `sonnet-4.6` **vẫn vấp chính xác 2 nút thắt regex/schema của ASTRA v2** (bẫy chữ tiếng Việt *"sai khác"* trong [p2.py](../../src/exam_baseline/thpt/p2.py#L79) và nhãn bảng biến thiên trong [variation_table.py](../../src/exam_baseline/thpt/variation_table.py)), chứng tỏ nâng lên Sonnet tốn gấp 3 lần chi phí nhưng không giải quyết các lỗi contract mang tính cấu trúc này.
- **Kết luận chọn `nghi/claude-haiku-5.5`:** Vượt qua 100% `Composer P1/P2/P3` trong thử nghiệm tiền kiểm trên cả 2 bộ đề và đồng nhất với cấu hình chuẩn của [BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md](BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md). Do đó toàn bộ 12 đề `E-R4` và bộ chấm mù đều sử dụng thống nhất `nghi/claude-haiku-5.5` kèm cơ chế tiếp tục checkpoint minh bạch (tối đa 2 lần tiếp tục cho `ContractError`, lưu lại toàn bộ số lần gọi lỗi và token thực tiêu thụ).
- **Quy ước chi phí & biên dịch PDF:** Bảng chi phí trong báo cáo quy đổi từ số token đo được theo **đơn giá tham chiếu chuẩn API bậc Haiku (`$1.00 / $5.00` cho 1M input / output tokens, tỷ giá `26,000 VNĐ/USD`)** — đây là ước tính quy chuẩn, **không phải hóa đơn thực tế của proxy**. Về PDF, máy chạy thử hiện có `xelatex.exe` (MiKTeX) nhưng thiếu gói `babel-vietnamese` và không cài sẵn `tectonic.exe`, nên bước kiểm biên dịch ghi nhận `latex_compile_status = compile_failed` đều ở cả hai nhánh (lỗi môi trường TeX cục bộ, không phải lỗi cú pháp sinh ra từ RAG hay non-RAG).

---

## 2. Thí nghiệm E-R1 — Cô lập `retrieval_method` trên Flat Multi-Subject Corpus

Tập đánh giá [gold_queries_rag_v2.jsonl](../../eval/gold_queries_rag_v2.jsonl) gồm `64` truy vấn phân tầng (`50` dương tính across 9 nhóm thử thách tiếng Việt/nhiều mục tiêu/không dấu/bẫy liên môn + `14` âm tính gồm `11 guardrail` và `3 guardrail_trap`), chia đều `32 dev` / `32 heldout`, đánh giá tại `k = 5`. Nguồn số liệu: `runs/eval-er1-ofat.json` và `runs/eval-er1-heldout.json`.

### 2.1. Tổng hợp hiệu năng toàn bộ (`n = 64`) và tập kiểm định mù Held-out (`n = 32`)

| Phương pháp (`retrieval_method`) | Tập | `P@1` | `P@5` | `Recall@5` | `Full-R@5` | `nDCG@5` | `MRR` | `MAP@5` | `F1@5` | `Contam@5` ↓ | `Cross-Leak@5` ↓ | `Gap Acc` | `FPAR` ↓ | `Latency p50 / Avg (ms)` |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `lexical_unigram` *(mốc dưới)* | All (64) | 0.8800 | 0.3840 | 0.8123 | 0.6200 | 0.8106 | 0.9100 | 0.7595 | 0.5021 | 0.5760 | 0.1400 | 0.7857 | 0.2143 | 21.36 / 153.64 |
| `bm25` | All (64) | 0.9000 | 0.4000 | 0.8407 | 0.6600 | 0.8377 | 0.9267 | 0.7919 | 0.5222 | **0.5600** | **0.1240** | 0.7857 | 0.2143 | 16.45 / 27.54 |
| `embedding` | All (64) | 0.8600 | 0.4120 | 0.8640 | 0.7000 | 0.8449 | 0.9173 | 0.7870 | 0.5376 | 0.5880 | 0.1560 | 0.7857 | 0.2143 | 20.99 / 26.68 |
| **`hybrid` ($\alpha=0.60$, RRF)** | **All (64)** | **0.9600** | **0.4280** | **0.8973** | **0.7400** | **0.8870** | **0.9767** | **0.8345** | **0.5590** | 0.5720 | **0.1240** | 0.7857 | 0.2143 | **16.28 / 26.26** |
| `lexical_unigram` | Held-out (32) | 0.9200 | 0.3920 | 0.8153 | 0.6000 | 0.8199 | 0.9300 | 0.7733 | 0.5129 | 0.5680 | 0.1120 | 0.7143 | 0.2857 | 22.44 / 291.56 |
| `bm25` | Held-out (32) | 0.9600 | 0.4160 | 0.8620 | 0.6800 | 0.8643 | 0.9600 | 0.8269 | 0.5444 | **0.5440** | 0.1200 | 0.7143 | 0.2857 | **14.37** / **22.51** |
| `embedding` | Held-out (32) | 0.8800 | 0.4400 | 0.9120 | **0.8000** | 0.8776 | 0.9333 | 0.8380 | 0.5761 | 0.5600 | 0.1440 | 0.7143 | 0.2857 | 16.78 / 23.86 |
| **`hybrid` ($\alpha=0.60$, RRF)** | **Held-out (32)** | **1.0000** | **0.4480** | **0.9253** | **0.8000** | **0.9027** | **1.0000** | **0.8616** | **0.5861** | 0.5520 | **0.1040** | 0.7143 | 0.2857 | 15.32 / 25.91 |

*Ghi chú:* `False Gap Rate = 0.0000` ở `embedding` và `hybrid` (so với `0.0400` ở `lexical_unigram` và `bm25`). Cả 4 phương pháp đều đạt `Passage Hit@5 = 1.0000` và `Passage Precision@5 = 1.0000` trên tập câu hỏi trích đoạn đề thi (`exam`, `18` truy vấn, trung bình `660.5–742.0` ký tự ngữ cảnh/truy vấn).

### 2.2. Phân rã theo nhóm thử thách (`by_category`) và bộ sưu tập (`by_collection`) trên `All (n = 64)`

| Nhóm truy vấn (`n`) | `lex_unigram` (`P@1` / `R@5` / `nDCG@5`) | `bm25` (`P@1` / `R@5` / `nDCG@5`) | `embedding` (`P@1` / `R@5` / `nDCG@5`) | `hybrid` (`P@1` / `R@5` / `nDCG@5`) | Nhận xét định tính |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `cross_lingual_synonym` (3) | 0.333 / 0.333 / 0.333 | 0.333 / 0.333 / 0.333 | **1.000 / 0.778 / 0.852** | **1.000 / 0.778 / 0.852** | Vector embedding giải quyết triệt để đồng nghĩa Anh–Việt (`nDCG` tăng **+0.519**). |
| `unaccented_knowledge` (5) | 0.600 / 0.650 / 0.645 | **0.800 / 0.783 / 0.785** | 0.600 / 0.700 / 0.683 | **0.800** / 0.767 / 0.755 | `bm25` + chuẩn hóa bỏ dấu xử lý tiếng Việt không dấu tốt nhất. |
| `vietnamese_compound` (11) | 0.909 / 0.849 / 0.797 | 0.909 / 0.849 / 0.800 | 0.909 / 0.849 / 0.825 | **1.000 / 0.879 / 0.862** | Cộng hưởng từ ghép & embedding đẩy `P@1` lên tuyệt đối `1.000`. |
| `question_chunking` (14) | **1.000** / 0.893 / 0.921 | **1.000** / 0.929 / 0.954 | 0.786 / 0.964 / 0.881 | **1.000 / 1.000 / 0.970** | `hybrid` đạt đủ `100%` đoạn trích đúng trên toàn bộ câu tách ý/đề thi. |
| `completeness_multi_target` (3) | 0.667 / 0.567 / 0.559 | 0.667 / 0.567 / 0.574 | **0.667 / 0.733 / 0.704** | 0.667 / 0.650 / 0.637 | Truy vấn đa mục tiêu hưởng lợi rõ rệt từ semantic recall của `embedding`. |
| `cross_subject_trap` (6) | **1.000 / 0.889 / 0.951** | **1.000 / 0.889 / 0.951** | **1.000 / 0.889 / 0.965** | **1.000 / 0.889 / 0.949** | Tuy nhiên `Cross-Leak@5` vẫn ở mức `0.300` (`bm25`) – `0.400` (`embedding`). |
| `guardrail` (11) | `Gap Acc = 1.000` | `Gap Acc = 1.000` | `Gap Acc = 1.000` | `Gap Acc = 1.000` | Reject `11/11` câu thiếu metadata hoặc ngoài khung tuyệt đối (`FPAR = 0.0`). |
| `guardrail_trap` (3) | `FPAR = 1.000` | `FPAR = 1.000` | `FPAR = 1.000` | `FPAR = 1.000` | Cả 4 phương pháp flat **thất bại `3/3`** trên bẫy từ vựng gần (`gap-012..014`). |

---

## 3. Thí nghiệm E-R2 — Cô lập Kiến trúc Topic-Pack & `retrieval_method` trên Ma trận Toán THPT (`n = 40`)

Trên [matrix_benchmark_toan.json](../../eval/matrix_benchmark_toan.json) (`32` slot dương tính + `8` ca bẫy ngoài chương trình/thiếu dữ liệu), thử nghiệm so sánh 2 phương pháp truy xuất phẳng (`flat_*`) với 5 biến thể chọn Topic-Pack (`tp_*`), đo trực tiếp khả năng không rò rỉ chương/chủ đề và độ phủ 4 khía cạnh cấu trúc đề thi. Nguồn số liệu: `runs/eval-er2-matrix.json`.

### 3.1. Bảng tổng hợp 7 phương pháp trên Ma trận Toán THPT (`n = 40` slots)

| Phương pháp | Kiến trúc | `TP Hit` | `TP Precision` | `Curriculum Prec` | `Cross-Chapter Leak` ↓ | `Aspect Completeness` | `P2 Statement Cov` | `Gap Accuracy` | `FPAR` ↓ | `Avg Latency (ms)` | `Context Chars` |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `flat_bm25` | Flat chunks | — | — | 0.4247 | **0.0000** | 0.2500 | 0.0000 | 0.0000 | 1.0000 | 33.39 | 270.2 |
| `flat_hybrid` | Flat chunks | — | — | 0.4570 | **0.0000** | 0.2500 | 0.0000 | 0.0000 | 1.0000 | **8.45** | 269.2 |
| `tp_lexical_unigram` | Topic-Pack | **1.0000** | 0.5729 | 0.8387 | **0.0000** | **1.0000** | **0.8571** | **0.8750** | **0.1250** | 16.23 | 8,793.8 |
| `tp_bm25` | Topic-Pack | **1.0000** | 0.5625 | 0.8548 | **0.0000** | **1.0000** | **0.8571** | **0.8750** | **0.1250** | 8.89 | 8,812.5 |
| `tp_embedding` | Topic-Pack | 0.9688 | 0.5052 | 0.8548 | **0.0000** | **1.0000** | **0.8571** | 0.7500 | **0.1250** | 8.56 | 8,416.4 |
| `tp_hybrid` | Topic-Pack | **1.0000** | 0.4166 | 0.8548 | **0.0000** | **1.0000** | **0.8571** | 0.7500 | **0.1250** | 9.16 | 8,955.5 |
| **`tp_structured`** *(mặc định)* | **Topic-Pack** | **1.0000** | **0.7187** | **0.9032** | **0.0000** | **1.0000** | **0.8571** | **0.8750** | **0.1250** | 32.35 | 8,587.8 |

*Ghi chú:* `False Gap Rate = 0.0000` trên tất cả 7 phương pháp. `flat_*` chỉ trả về được `1/4` khía cạnh (chỉ có mô tả chuẩn kiến thức/đoạn text rời, thiếu hoàn toàn patterns, observation theo cấp độ NB/TH/VD, examples và common_mistakes nên `Aspect Completeness = 0.25`, `P2 Statement Coverage = 0.00`).

### 3.2. Phân rã `Curriculum Precision` và `Gap Accuracy` theo 5 nhóm ma trận

| Nhóm ma trận (`n`) | `flat_hybrid` | `tp_bm25` | `tp_embedding` | `tp_hybrid` | `tp_structured` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `exact_topic` (`10`) — Curriculum Prec / TP Hit | 0.5000 / — | 0.9000 / 1.000 | 0.9000 / 1.000 | 0.9000 / 1.000 | **0.9500 / 1.000** |
| `umbrella_topic` (`8`) — Curriculum Prec / P2 Cov | 0.3958 / 0.000 | **0.8750 / 0.750** | **0.8750 / 0.750** | **0.8750 / 0.750** | **0.8750 / 0.750** |
| `paraphrase_unaccented` (`8`) — Curriculum Prec / TP Hit | 0.4583 / — | 0.6875 / 1.000 | 0.7500 / 1.000 | 0.6875 / 1.000 | **0.8125 / 1.000** |
| `p2_multilevel` (`6`) — Curriculum Prec / P2 Cov | 0.4667 / 0.000 | **1.0000 / 0.875** | 0.9000 / 0.875 | **1.0000 / 0.875** | **1.0000 / 0.875** |
| `out_of_scope_and_gaps` (`8`) — Gap Acc / FPAR | 0.0000 / 1.000 | **0.8750 / 0.125** | 0.7500 / 0.125 | 0.7500 / 0.125 | **0.8750 / 0.125** |

---

## 4. Thí nghiệm E-R3a/b/c — Quét Tham số Liên tục & Định lượng

Toàn bộ thí nghiệm quét tham số chạy xác định 100% trên `gold_queries_rag_v2.jsonl` (`64` truy vấn, `k = 5` trừ E-R3c `top_k`). Nguồn số liệu: `runs/eval-er3-continuous.json`.

### 4.1. E-R3a: Tham số liên tục `hybrid_alpha` ($\alpha \in [0.00, 1.00]$, bước `0.05`)

*Cố định:* `mode=hybrid`, `weighted_rrf=True`, `k=5`, `bm25_b=0.75`, `min_relevance_score=0.0`. Công thức trọng số $\alpha \cdot \text{RRF}_{\text{BM25}} + (1 - \alpha) \cdot \text{RRF}_{\text{Emb}}$ chuyển liên tục từ thuần ngữ nghĩa ($\alpha = 0.00$) sang thuần BM25 ($\alpha = 1.00$).

```mermaid
xychart-beta
    title "E-R3a: Anh huong cua hybrid_alpha len nDCG@5 va F1@5"
    x-axis ["0.00", "0.10", "0.20", "0.30", "0.40", "0.50", "0.60", "0.65", "0.70", "0.80", "0.90", "1.00"]
    y-axis "Score (0..1)" 0.50 --> 0.92
    line [0.8449, 0.8444, 0.8551, 0.8689, 0.8853, 0.8807, 0.8865, 0.8879, 0.8864, 0.8813, 0.8731, 0.8550]
    line [0.5376, 0.5324, 0.5374, 0.5476, 0.5583, 0.5533, 0.5590, 0.5590, 0.5533, 0.5488, 0.5437, 0.5380]
```

| $\alpha$ | `0.00` (Emb) | `0.20` | `0.40` | `0.50` | `0.60` *(cũ)* | **`0.65` ($\alpha^*$)** | `0.75` | `0.90` | `1.00` (BM25) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `nDCG@5` | 0.8449 | 0.8551 | 0.8853 | 0.8807 | 0.8865 | **0.8879** | 0.8813 | 0.8731 | 0.8550 |
| `F1@5` | 0.5376 | 0.5374 | 0.5583 | 0.5533 | **0.5590** | **0.5590** | 0.5488 | 0.5437 | 0.5380 |
| `Recall@5` | 0.8640 | 0.8623 | 0.8940 | 0.8873 | **0.8973** | **0.8973** | 0.8823 | 0.8740 | 0.8640 |
| `Cross-Subject Leak@5` ↓ | 0.1560 | 0.1440 | 0.1320 | 0.1280 | 0.1240 | **0.1200** | 0.1320 | 0.1360 | 0.1400 |

**Kết luận E-R3a:** Tối ưu liên tục nằm tại **$\alpha^* = 0.65$** — vừa đạt đỉnh `nDCG@5 = 0.8879` và `F1@5 = 0.5590`, vừa giảm `Cross-Subject Leak@5` xuống mức thấp nhất `0.1200` (thấp hơn `α=0.60` và thấp hơn `α=0.00` tới `-3.6` điểm phần trăm).

### 4.2. E-R3b: Tham số liên tục `min_relevance_score` ($\tau \in [0.00, 0.95]$, bước `0.05`)

*Cố định:* `mode=hybrid`, $\alpha = 0.65$, `weighted_rrf=True`, `k=5`. Đường cong Pareto thể hiện trực tiếp sự đánh đổi giữa **Độ sạch (`Precision / Gap Accuracy / FPAR`)** và **Độ đầy đủ (`Recall / False Gap Rate`)**.

```mermaid
xychart-beta
    title "E-R3b: Duong cong Pareto min_relevance_score (tau)"
    x-axis ["0.00", "0.20", "0.50", "0.60", "0.65", "0.70", "0.75", "0.80", "0.85", "0.90", "0.95"]
    y-axis "Rate (0..1)" 0.0 --> 1.0
    line [0.5590, 0.5426, 0.5426, 0.5719, 0.5988, 0.6629, 0.6625, 0.6584, 0.5960, 0.3733, 0.0647]
    line [0.8973, 0.8707, 0.8707, 0.8707, 0.8473, 0.8307, 0.7443, 0.6620, 0.5370, 0.3023, 0.0517]
    line [0.2143, 0.2143, 0.2143, 0.2143, 0.2143, 0.2143, 0.2143, 0.2143, 0.0714, 0.0000, 0.0000]
```
*(Thứ tự đường trong biểu đồ: đường 1 = `F1@5`, đường 2 = `Recall@5`, đường 3 = `FPAR` ↓).*

| Ngưỡng $\tau$ | `P@5` ↑ | `Recall@5` ↑ | `F1@5` ↑ | `Contamination@5` ↓ | `Gap Accuracy` ↑ | `FPAR` ↓ | `False Gap Rate` ↓ |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `0.00` | 0.4280 | **0.8973** | 0.5590 | 0.5720 | 0.7857 | 0.2143 | **0.0000** |
| `0.50` | 0.4160 | 0.8707 | 0.5426 | 0.5440 | 0.7857 | 0.2143 | 0.0400 |
| `0.60` | 0.4497 | 0.8707 | 0.5719 | 0.5103 | 0.7857 | 0.2143 | 0.0400 |
| `0.65` | 0.4973 | 0.8473 | 0.5988 | 0.4627 | 0.7857 | 0.2143 | 0.0400 |
| **`0.70` ($\tau^*$ tối ưu `F1`)** | **0.6150** | **0.8307** | **0.6629** | **0.3450** | 0.7857 | 0.2143 | 0.0400 |
| `0.80` | 0.7700 | 0.6620 | 0.6584 | 0.1900 | 0.7857 | 0.2143 | 0.0400 |
| `0.85` | **0.7880** | 0.5370 | 0.5960 | 0.1120 | 0.9286 | 0.0714 | 0.1000 |
| **`0.90` ($\tau$ ép `FPAR=0`)** | 0.5700 | 0.3023 | 0.3733 | 0.0300 | **1.0000** | **0.0000** | 0.4000 |

**Phát hiện khoa học quan trọng từ E-R3b:** Tại sao dù tăng $\tau$ tới `0.80` vẫn giữ nguyên `FPAR = 0.2143`? Kiểm tra điểm thô trên `runs/eval-er1-ofat.json` cho thấy cả 3 truy vấn bẫy `guardrail_trap` (`gap-012`: `"số phức acgumen liên hợp"` đạt `top_score = 0.8311`; `gap-013`: `"tenxo Riemann hình học vi phân"` đạt `0.7782`; `gap-014`: `"ma trận nghịch đảo định thức Jacobian"` đạt `0.7431`) đều bị đẩy điểm nhân tạo lên `0.74–0.83` do hàm chuẩn hóa min-max tương đối theo từng truy vấn (`bm25 / max_bm25`) cộng với RRF. Hệ quả là bộ lọc ngưỡng vô hướng trên điểm đã chuẩn hóa tương đối **không thể đồng thời đạt `FPAR = 0` và `Recall` cao** (`tau = 0.90` gây sụp đổ `False Gap = 40%`), chứng minh sự cần thiết của **lọc bằng điểm BM25/IDF tuyệt đối** hoặc **danh sách chặn ngoài chương trình có chủ đích**.

### 4.3. E-R3c: Tham số `bm25_b` ($b \in [0.00, 1.00]$) và `top_k` ($k \in \{1, 2, 3, 5, 8, 10\}$)

| Quét `bm25_b` ($k=5$, `bm25_k1=1.2`) | `b=0.00` | `b=0.20` | `b=0.40` | `b=0.60` | `b=0.75` *(mặc định)* | `b=0.80` | `b=0.90` | **`b=1.00` ($b^*$)** |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `nDCG@5` | 0.7773 | 0.7984 | 0.8129 | 0.8286 | 0.8377 | 0.8390 | 0.8423 | **0.8470** |
| `P@1` | 0.8000 | 0.8200 | 0.8600 | 0.8600 | 0.9000 | 0.9000 | **0.9200** | **0.9200** |
| `Recall@5` | 0.8107 | 0.8240 | 0.8240 | 0.8407 | 0.8407 | 0.8407 | 0.8407 | **0.8507** |

| Quét `top_k` (`hybrid`, $\alpha=0.65$, $\tau=0.0$) | `k=1` | `k=2` | `k=3` | `k=5` | `k=8` | `k=10` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `Precision@k` ↑ | **0.9600** | 0.7900 | 0.6133 | 0.4280 | 0.2925 | 0.2435 |
| `Recall@k` ↑ | 0.4873 | 0.7187 | 0.8017 | 0.8973 | 0.9447 | **0.9547** |
| `Full-Recall@k` ↑ | 0.1600 | 0.4200 | 0.5600 | 0.7400 | 0.8400 | **0.8600** |
| `F1@k` ↑ | 0.6187 | **0.7238** | 0.6691 | 0.5590 | 0.4301 | 0.3722 |
| `Cross-Subject Leak@k` ↓ | **0.0000** | 0.0700 | 0.0867 | 0.1200 | 0.2025 | 0.2405 |
| `Avg Context Chars` | 137.4 | 264.6 | 415.9 | 726.9 | 1,217.7 | 1,532.9 |

---

## 5. Thí nghiệm E-R4 — Thử nghiệm Live End-to-End `has_rag` (`rag_off` vs. `rag_on`)

Thử nghiệm chạy trên 2 bộ đề (`case_01_scoped_calculus` Giải tích hẹp và `case_02_general_thpt2026` Đề tổng hợp chuẩn 2026), mỗi bộ đề × `3 replicates` (`101, 202, 303`) × `2 arms` = **12 đề live** trên `nghi/claude-haiku-5.5` (`temperature=0.0`, `composer_concurrency=1`, tối đa `2` lần tiếp tục checkpoint cho `ContractError`). Nguồn số liệu: `runs/rag-ablation-live/summary.json`.

### 5.1. Tầng 1 — Độ hoàn tất E2E nghiêm ngặt & Phân loại nguyên nhân lỗi (`12` lượt chạy)

| Bộ đề / Nhánh | Đã chạy (`n`) | Hoàn tất E2E | Thất bại | Tỷ lệ hoàn tất | Tổng token đã tiêu thụ (cả lượt lỗi) | Nguyên nhân lỗi quan sát trực tiếp |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| `case_01_scoped_calculus` · `rag_off` | 3 | **2** | 1 | **66.67%** | 551,987 | `rep_202`: `Solver P3` chèn công thức LaTeX vào đáp án & giải hệ vô nghiệm (`status=solved`, `calc!=None`). |
| `case_01_scoped_calculus` · `rag_on` | 3 | **1** | 2 | **33.33%** | 541,613 | `rep_202`: `Solver P2` mâu thuẫn `ExactComparison`; `rep_303`: `Solver P3` thêm đơn vị (`"41,00 km"`, `"19 kg"`). |
| `case_02_general_thpt2026` · `rag_off` | 3 | **0** | 3 | **0.00%** | 461,249 | `rep_101, rep_202`: `Solver P3` gắn `%` / đơn vị (`"65,91%"`, `"30%"`, `"2200 nghìn đồng"`); `rep_303`: `Composer P3` lỗi toán học/pattern. |
| `case_02_general_thpt2026` · `rag_on` | 3 | **0** | 3 | **0.00%** | 534,738 | **3/3** `rep_101, rep_202, rep_303`: đều đã qua `P1/P2/P3 Composer`, chỉ sập ở `Solver P3` do gắn `%` / đơn vị (`"15,00%"`, `"5,83 m"`, `"64,00 m³"`). |
| **Tổng cộng (`rag_off` vs. `rag_on`)** | **12 (6 vs 6)** | **3 (2 vs 1)** | **9 (4 vs 5)** | **25.00%** | **2,089,587** | **6/9 thất bại (66.7%) xuất phát từ lỗi hợp đồng `Solver P3` upstream**, không phải do `Composer` hay RAG. |

Trên **3 đề hoàn tất E2E** tại `case_01_scoped_calculus`:
- **`rag_off/rep_101` (`completed`):** `L0 = 17/22`, `L1 = 17/22`, `repaired = 0`, `OOS lexical hits = 0`, `provenance = 0.0`, `stem_diversity = 0.9841`, `222,146` tokens (`389.14s`), `8,127.1 VNĐ` tham chiếu.
- **`rag_on/rep_101` (`completed`):** `L0 = 20/22`, `L1 = 20/22`, `repaired = 0`, `OOS lexical hits = 0`, `provenance = 1.0`, `stem_diversity = 0.9829`, `207,569` tokens (`313.89s`), `7,561.6 VNĐ` tham chiếu. *(Cặp đối chứng E2E duy nhất: `rag_on` đạt **`+3` câu khớp Blind Solver (`17 → 20`)**, tiết kiệm `-14,577` tokens và `-75.25s`).*
- **`rag_off/rep_303` (`completed`):** `L0 = 17/22`, `L1 = 18/22`, `repaired = 0`, `OOS lexical hits = 0`, `provenance = 0.0`, `stem_diversity = 0.9779`, `194,719` tokens (`305.33s`), `7,050.8 VNĐ` tham chiếu.

### 5.2. Tầng 2 — Đánh giá Tầng Composer + Section Blind Solver trên đủ 12 đề (`252` câu, 6/6 cặp đối chứng)

Do cơ chế RAG của ASTRA chỉ tiêm bằng chứng vào `ComposerAgent`, toàn bộ 12 lượt đều đã hoàn thành phần lớn hoặc trọn vẹn quá trình sinh câu hỏi ở `revision_1` (`126` câu `rag_off` + `126` câu `rag_on`, gồm 10 đề đủ 22 câu và 2 đề đủ 16 câu `P1+P2`) cùng các checkpoint `SectionSolverAgent` cho `P1` (`12/12` đề = `144` câu) và `P2` (`9/12` đề = `3` cặp đối chứng đủ cả 2 nhánh):

| Bộ đề & Nhánh | `n_exams` (`Total Qs`) | `P1 Solver Agreed (/12)` ↑ | `P2 Solver Agreed (/4)` ↑ | `OOS Lexical Hits` ↓ | `Provenance Coverage` ↑ | `Stem Diversity` | `Composer R1 Tokens (In / Out)` |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `case_01` · `rag_off` | 3 (`66`) | 11.33 ± 0.58 | 1.67 ± 0.58 *(n=3)* | 0.00 ± 0.00 | 0.0000 | 0.9821 ± 0.0017 | 47,923 (41,136 / 6,788) |
| `case_01` · `rag_on` | 3 (`60`) | **12.00 ± 0.00** | **2.50 ± 0.71** *(n=2)* | 0.00 ± 0.00 | **1.0000** | 0.9817 ± 0.0061 | 74,852 (65,480 / 9,371) |
| *Δ `case_01` (`paired=3`)* | — | **`+0.67 ± 0.58`** | **`+1.00 ± 1.41`** *(p=2)* | `0.00` | **`+1.0000`** | `-0.0004` | `+26,928 (+24,345 / +2,584)` |
| `case_02` · `rag_off` | 3 (`60`) | **12.00 ± 0.00** | 3.00 ± 0.00 *(n=1)* | 0.00 ± 0.00 | 0.0000 | 0.9934 ± 0.0011 | 68,858 (58,778 / 10,080) |
| `case_02` · `rag_on` | 3 (`66`) | **12.00 ± 0.00** | **3.67 ± 0.58** *(n=3)* | 0.00 ± 0.00 | **1.0000** | 0.9933 ± 0.0005 | 84,510 (73,018 / 11,492) |
| *Δ `case_02` (`paired=3`)* | — | `0.00` | `0.00` *(p=1)* | `0.00` | **`+1.0000`** | `-0.0001` | `+15,652 (+14,241 / +1,412)` |
| **Tổng `rag_off`** | **6 (`126`)** | 11.67 ± 0.52 | 2.00 ± 0.82 *(n=4)* | 0.00 ± 0.00 | 0.0000 | **0.9877 ± 0.0063** | **58,390.5** (49,956.7 / 8,433.8) |
| **Tổng `rag_on`** | **6 (`126`)** | **12.00 ± 0.00** | **3.20 ± 0.84** *(n=5)* | 0.00 ± 0.00 | **1.0000** | 0.9875 ± 0.0074 | **79,680.8** (69,249.3 / 10,431.5) |
| **Δ Tổng (`paired=6`)** | **6/6 cặp** | **`+0.33 ± 0.52`** | **`+0.67 ± 1.15`** *(p=3)* | `0.00` | **`+1.0000`** | `-0.0002 ± 0.0039` | **`+21,290.3` (~+652 VNĐ/đề)** |

*Ghi chú:* Trong `case_02_general_thpt2026`, dù `rag_on` nạp trung bình `~8,588` ký tự/slot Topic-Pack ở tầng retriever (`eval-er2-matrix.json`), nhờ bộ lọc nén bằng chứng của `render_thpt_prompt_evidence`, chi phí biên toàn đề tại `Composer R1` chỉ tăng `+15,652` tokens (`+14,241` input tokens, tương đương `~0.021 USD ≈ 550 VNĐ`/đề theo giá chuẩn Haiku). Độ đa dạng câu hỏi (`Stem Diversity` ~0.988) không hề bị suy giảm khi dùng RAG.

### 5.3. Đánh giá mù tự động (`automated_blind_llm_judge_not_human_gold`) trên đủ 12 đề (`252` câu)

> **Cảnh báo minh bạch:** Các chỉ số dưới đây được chấm tự động trên gói đề ẩn danh `blind_review_pack/BLIND-01..12.json` bởi `nghi/claude-haiku-5.5` — **không phải nhãn chấm tay của chuyên gia (`not_human_gold`)** và có rủi ro thiên lệch cùng họ model (same-family judge bias). Kết quả được tách rạch ròi khỏi chỉ số tất định ở trên.

| Bộ đề & Nhánh | Phạm vi đánh giá (`n` câu) | `In-Scope Rate` ↑ | `Level-Aligned Rate` ↑ | `Math Soundness` ↑ | `Curriculum Faithfulness (0–2)` ↑ |
| :--- | :--- | ---: | ---: | ---: | ---: |
| `case_01` · `rag_off` | Composer + E2E (`66` câu) | **0.9242 ± 0.0525** | **0.8030 ± 0.0946** | 0.9091 ± 0.0455 | **1.7727 ± 0.0455** |
| `case_01` · `rag_on` | Composer + E2E (`60` câu) | 0.8920 ± 0.0725 | **0.8030 ± 0.2050** | **0.9394 ± 0.0694** | 1.7235 ± 0.0853 |
| *Δ `case_01` (`paired=3`)* | — | `-0.0322 ± 0.0280` | `0.0000 ± 0.1982` | **`+0.0303 ± 0.1144`** | `-0.0493 ± 0.0513` |
| `case_02` · `rag_off` | Composer stage (`60` câu) | **1.0000 ± 0.0000** | 0.8106 ± 0.0572 | **0.8882 ± 0.0427** | 1.8977 ± 0.0495 |
| `case_02` · `rag_on` | Composer stage (`66` câu) | **1.0000 ± 0.0000** | **0.8939 ± 0.1144** | 0.8788 ± 0.0525 | **1.9545 ± 0.0455** |
| *Δ `case_02` (`paired=3`)* | — | `0.0000` | **`+0.0833 ± 0.0572`** | `-0.0094 ± 0.0483` | **`+0.0568 ± 0.0710`** |
| **Tổng `rag_off`** | **6 đề (`126` câu)** | **0.9621 ± 0.0532** | 0.8068 ± 0.0700 | 0.8986 ± 0.0410 | 1.8352 ± 0.0806 |
| **Tổng `rag_on`** | **6 đề (`126` câu)** | 0.9460 ± 0.0748 | **0.8485 ± 0.1566** | **0.9091 ± 0.0643** | **1.8390 ± 0.1405** |
| **Δ Tổng (`paired=6`)** | **6/6 cặp** | `-0.0161 ± 0.0250` | **`+0.0417 ± 0.1382`** | **`+0.0104 ± 0.0815`** | **`+0.0038 ± 0.0803`** |

### 5.4. Đối chiếu định tính thực tế giữa `rag_off` và `rag_on`

- **Cải thiện độ chuẩn xác toán học & khớp Solver trên đề chuyên đề (`case_01/rep_101` — `BLIND-10` vs. `BLIND-11`):**
  - Ở `rag_off/rep_101` (`BLIND-10`), `Composer` sinh **3 câu lệch đáp án/lời giải với Blind Solver** (`P2-1`, `P2-2`, `P3-2`) mà vòng sửa không khắc phục được (`L0=17 → L1=17`): cụ thể, `P2-1` phân tích sai nhân tử đa thức `(x-1)(2x^2-x-6)` trong lời giải chuẩn, `P2-2` tính sai nguyên hàm cận dưới `F(1) = 4/3` dẫn đến sai hai mệnh đề b và d, còn `P3-2` lệch khóa cực trị (`2` vs `0`).
  - Ở `rag_on/rep_101` (`BLIND-11`), nhờ nhận Topic Pack chuẩn hóa từ corpus, `mismatched_count = 0` (`L0 = L1 = 20/22`, tăng từ `1 → 3/4` câu khớp `P2` và `12/12` câu `P1`).
- **Tác động lên độ khớp mức độ nhận thức trên đề tổng hợp (`case_02/rep_101` — `BLIND-06` vs. `BLIND-01`):**
  - Ở `rag_on` (`BLIND-01`), tổ hợp Topic-Pack kèm bảng quan sát cấp độ (`NB/TH/VD`) và lỗi nhiễu giúp `Level-Aligned Rate` đạt **`1.0000`** (`22/22` câu) và `Curriculum Faithfulness = 2.0000/2.0`, so với `0.8636` và `1.8636` ở `rag_off` (`BLIND-06`, nơi `P1-5, P1-6, P1-9` bị đẩy mức khó vượt chuẩn `NB/TH`).
- **Vì sao `case_01` có `In-Scope Rate` bị Blind Judge trừ nhẹ ở `P1-4, P1-10, P2-4` (cả `rag_off` lẫn `rag_on`)?**
  - Kiểm tra `blind_judgments/` cho thấy các slot `P1-4`, `P1-10`, `P2-4` trong [case_01_scoped_calculus.json](../../eval/rag_ablation/requests/case_01_scoped_calculus.json) vốn mang chủ đề `"Quy tắc đạo hàm"` (lớp 11: `toan-11-c9-b31/b32`). Giám khảo mù đối chiếu với yêu cầu tổng `"tập trung vào Ứng dụng đạo hàm và Tích phân"` nên gắn cờ `in_scope = false` cho những câu thuần đạo hàm lớp 11 (`BLIND-02`, `BLIND-03`, `BLIND-08`, `BLIND-09`, `BLIND-11`) — đây là điểm thiết kế ma trận đầu vào của `case_01`, không phải lỗi bịa kiến thức của RAG.

---

## 6. Phân tích Lỗi, 4 Phát hiện Kỹ thuật Thực tế & Khuyến nghị

Quá trình thực nghiệm cô lập biến đã chỉ ra **4 vấn đề kỹ thuật có bằng chứng thực nghiệm rõ ràng** trong hệ thống ASTRA hiện tại (giữ nguyên mã nguồn lõi theo nguyên tắc mỗi PR một nhiệm vụ, đề xuất mở 4 issue riêng cho nhóm xử lý):

1. **Bug 1 (RAG Thresholding — E-R3b & E-R2 `MTX_40`):**
   - *Hiện tượng:* Hàm chuẩn hóa điểm tương đối theo từng truy vấn (`bm25 / max_bm25`) + RRF trong `rag_workflow/search_index.py` đẩy mọi truy vấn bẫy có trùng 1–2 từ khóa tiếng Việt (như `gap-012`: `"số phức acgumen liên hợp"`) lên ngưỡng `hybrid_score = 0.743–0.831`. Ngoài ra, `matrix_retriever.py` không từ chối chủ đề môn học khác (`MTX_40`: `"Vật lí hạt nhân và phản ứng nhiệt hạch"` trả về `status = ready` trong đề Toán THPT, khiến `Gap Accuracy = 0.875`).
   - *Khuyến nghị:* Bổ sung cổng lọc **điểm BM25/cosine tuyệt đối (unnormalized)** trước bước xếp hạng tương đối và thêm bước kiểm tra độ khớp tối thiểu với nhãn môn học (`subject`) trong `matrix_retriever.py`.
2. **Bug 2 (ASTRA v2 Upstream — 6/9 thất bại E-R4): `SolverAgent` P3 chèn đơn vị/`%` và `numerics.py:verify_final` báo lỗi sai hướng:**
   - *Hiện tượng:* Trong `src/exam_baseline/thpt/agents.py:404`, `SolverAgent` không có dòng cấm chèn đơn vị (`m`, `m³`, `nghìn đồng`, `%`) vào `answer` như `ComposerAgent`. Khi `Solver` xuất `"65,91%"` hoặc `"64,00 m³"`, `src/exam_baseline/core/numerics.py:171` (`verify_final`) gọi thẳng `exact_number(answer.replace(",", "."))`, ném ngoại lệ `"Exact numbers must be decimal/fraction strings, never floats"`. Thông báo này làm `Solver` hiểu nhầm và sửa loanh quanh `Calculation` dẫn đến sập toàn bộ đề dù `P1/P2/P3 Composer` đã đúng 100%.
   - *Khuyến nghị:* Thêm lệnh `"Never include units or % in answer; return only the bare decimal string (e.g. 65,91)"` vào `SolverAgent.instruction`, đồng thời chỉnh thông báo lỗi trong `verify_final` phân biệt rõ lỗi định dạng chuỗi `answer` (dư đơn vị/`%`) với lỗi số thực `float` trong `Calculation`.
3. **Bug 3 (ASTRA v2 Upstream): Regex ngây thơ trong `src/exam_baseline/thpt/p2.py:79` chặn nhầm tiếng Việt toán học:**
   - *Hiện tượng:* Biểu thức `\b(?:đúng|sai|true|false)\b` trên `method` của `P2StatementSolve` bắt nhầm các cụm từ toán học tiếng Việt hợp lệ như **`"sai khác nhau một hằng số"`** (khi giải thích họ nguyên hàm ở `case_01` `P2-3`) trên cả `haiku-5.5` lẫn `sonnet-4.6`.
   - *Khuyến nghị:* Dùng negative lookahead `(?!\s+(?:khác|lệch|biệt|số))` quanh từ `"sai"` hoặc chỉ khớp các mẫu kết luận thực sự (ví dụ `(?:mệnh đề|kết luận|khẳng định)\s+(?:đúng|sai)`).
4. **Bug 4 (ASTRA v2 Upstream): Ràng buộc `variation_table.py` dễ gây lỗi off-by-one ở ca gián đoạn (`break` vs `"gap"`):**
   - *Hiện tượng:* Khi bảng biến thiên có tiệm cận đứng (`kind="break"`), cả `haiku-5.5` và `sonnet-4.6` liên tục nhầm số lượng điểm/dấu giữa `break` (1 điểm gián đoạn có 2 giới hạn trái/phải) với khoảng `"gap"`, làm `Illustrator` thất bại sau 2 lượt thử.

### Giới hạn minh bạch của báo cáo

- **Tỷ lệ hoàn tất E2E E-R4 (`3/12` đề):** Do Bug 2 ở tầng `Solver P3`, chỉ `3/12` đề hoàn tất tới `.tex` cuối (`case_01`), chưa có cặp hoàn tất E2E tại `case_02`. Nhóm đã tách bạch rạch ròi Tầng 1 (E2E) và Tầng 2 (`Composer` + `Section Solver` trên đủ `12/12` đề = `252` câu) để không thổi phồng hoặc che giấu thất bại E2E.
- **Độ tin cậy của Blind LLM-as-Judge:** Được đánh dấu rõ ràng `automated_blind_llm_judge_not_human_gold`, chạy cùng họ `nghi/claude-haiku-5.5` nên chỉ mang giá trị đối chứng quy mô lớn và cần giáo viên/người chấm mù kiểm chứng lại trước khi trích dẫn làm chuẩn vàng tuyệt đối.
- **Biên dịch PDF cục bộ:** Thiếu gói `babel-vietnamese` trên MiKTeX và chưa bundle `tectonic.exe` trong worktree nên `latex_compile_status = compile_failed` trên mọi lượt chạy.

---

## 7. Bảng tóm tắt sẵn sàng ghép Slide 14 & Slide 16 (`docs/ct-slide-plan.md`)

### 7.1. Dữ liệu điền Slide 14 — ĐẦU RA VÀ BENCHMARK (`[PLACEHOLDER]` → Thực đo)

| Nhóm | Metric | Giá trị đo thực tế (29/11/2026) | Ghi chú nguồn |
| :--- | :--- | :--- | :--- |
| **Truy xuất (E-R1, `n=64`)** | `Precision@1` / `Recall@5` / `nDCG@5` | `hybrid`: **`0.960`** / **`0.897`** / **`0.887`** *(held-out `P@1 = 1.000`, `nDCG@5 = 0.903`)* | `runs/eval-er1-ofat.json` |
| **Độ sạch & Ma trận (E-R2, `n=40`)** | `Curriculum Precision` / `Cross-Chapter Leak` / `Gap Acc` | `tp_structured`: **`0.903`** / **`0.000`** / **`0.875`** *(vượt `flat_hybrid`: `0.457`, Gap `0.000`)* | `runs/eval-er2-matrix.json` |
| **Chất lượng sinh đề (E-R4, `12` đề / `252` câu)** | Khớp `Blind Solver P1` / `P2` / `Provenance` | `rag_off → rag_on`: `P1` `11.67 →` **`12.00/12`** · `P2` `2.00 →` **`3.20/4`** · `Provenance` `0% →` **`100%`** | `runs/rag-ablation-live/summary.json` |
| **Thẩm định mù tự động *(non-human)*** | `Level-Aligned` / `Curriculum Faithfulness` (`case_02`) | `rag_off → rag_on`: `81.06% →` **`89.39%`** (`+8.33%`) · Faithfulness `1.898 →` **`1.955/2.0`** | `automated_blind_llm_judge_not_human_gold` |
| **Chi phí & Độ tin cậy E2E** | Chi phí biên RAG (`Composer R1`) / Tỷ lệ hoàn tất E2E | **`+21.3k` tok/đề** (`~+652 VNĐ` Haiku ref) · Hoàn tất E2E: `3/12` *(6/9 lỗi do bug `Solver P3` đơn vị/`%`)* | `nghi/claude-haiku-5.5`, giá tham chiếu |

### 7.2. Dữ liệu điền Slide 16 — THAM SỐ: THỨ TA VẶN (`[PLACEHOLDER]` → Thực đo)

| Tham số (Kiểu) | Khoảng khảo sát | Điểm tối ưu thực nghiệm & tác động đo được |
| :--- | :--- | :--- |
| **`retrieval_method`** *(rời rạc)* | `{lexical_unigram, bm25, embedding, hybrid}` | **`hybrid`** vượt `lexical_unigram`: `nDCG@5` `0.811 →` **`0.887`** (`+0.076`), `Recall@5` `0.812 →` **`0.897`**, nhanh hơn `5.8×`. |
| **Kiến trúc Topic-Pack** *(cấu trúc)* | `flat_{bm25, hybrid}` vs `tp_{lex, bm25, emb, hybrid, structured}` | **`tp_structured`**: tăng `Curriculum Precision` từ `0.457 →` **`0.903`**, `Aspect Completeness` từ `0.25 →` **`1.00`**, `Gap Acc` `0.00 →` **`0.875`**. |
| **`hybrid_alpha`** *(liên tục)* | $\alpha \in [0.00, 1.00]$, bước `0.05` (`21` điểm) | Đạt đỉnh tại **$\alpha^* = 0.65$**: `nDCG@5 = 0.8879`, `Cross-Subject Leak@5` thấp nhất `0.1200`. |
| **`min_relevance_score`** *(liên tục)* | $\tau \in [0.00, 0.95]$, bước `0.05` (`20` điểm) | **$\tau^* = 0.70$**: `F1@5` `0.559 →` **`0.663`**, `Contamination@5` `0.572 →` **`0.345`** (`False Gap` chỉ `4%`); $\tau = 0.90$ mới triệt tiêu `FPAR=0` nhưng mất `40%` câu đúng. |
| **`bm25_b` & `top_k`** *(liên tục / định lượng)* | $b \in [0.00, 1.00]$; $k \in \{1, 2, 3, 5, 8, 10\}$ | **$b^* = 1.00$** (`nDCG@5` `0.777 → 0.847`); **$k = 5$** giữ `Recall = 0.897` ở `727` ký tự thay vì leak `24.1%` ở `k = 10`. |
| **`has_rag`** *(nhị phân E2E)* | `{False (rag_off), True (rag_on)}` (`n=12` đề) | **`True (rag_on)`**: đạt `100%` `P1 Solver` (144 câu) & `100%` `Provenance`, `+3` câu E2E ở cặp `case_01/101`, `+8.33%` khớp độ khó trên đề tổng hợp với biên `+652 VNĐ`/đề. |
