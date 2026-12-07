# ASTRA RAG Benchmark Summary (OFAT Run — 2026-11-29)

**What this is:** A concise one-page summary of measured results from the ASTRA One-Factor-At-a-Time (OFAT) RAG benchmark suite (`E-R1` to `E-R4`). For full methodology, stratified breakdowns, error analysis, and Slide 14/16 tables, see [RAG_BENCHMARK_REPORT.md](RAG_BENCHMARK_REPORT.md).  
**Audience:** Team Trial and Success (CSC10014) and PR reviewers.  
**Pinned setup:** Branch `feat/chautanphat/rag-benchmark` (base `2177de7`) · Corpus `origin/staging/rag` (`8b8fb7b09182`, `corpus_sha256` `40e1440073fb00c8`) · Live model `nghi/claude-haiku-5.5` (`temperature=0.0`, `composer_concurrency=1`).

---

## 1. E-R1 — Retrieval Method Isolation (Flat Multi-Subject, `n = 64` / `32` Held-out, `k = 5`)

| Method | `P@1` | `Recall@5` | `Full-R@5` | `nDCG@5` | `MRR` | `F1@5` | `Cross-Leak@5` ↓ | `FPAR` ↓ | `Avg ms` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `lexical_unigram` | 0.880 | 0.812 | 0.620 | 0.811 | 0.910 | 0.502 | 0.140 | 0.214 | 153.6 |
| `bm25` | 0.900 | 0.841 | 0.660 | 0.838 | 0.927 | 0.522 | **0.124** | 0.214 | 27.5 |
| `embedding` | 0.860 | 0.864 | 0.700 | 0.845 | 0.917 | 0.538 | 0.156 | 0.214 | 26.7 |
| **`hybrid` ($\alpha=0.60$)** | **0.960** | **0.897** | **0.740** | **0.887** | **0.977** | **0.559** | **0.124** | 0.214 | **26.3** |

- **Held-out split (`n = 32`):** `hybrid` reaches `P@1 = 1.000`, `MRR = 1.000`, `Recall@5 = 0.925`, `Full-Recall@5 = 0.800`, `nDCG@5 = 0.903`, `Cross-Leak@5 = 0.104`.

---

## 2. E-R2 — Topic-Pack Architecture vs. Flat Retrieval (Toán THPT Matrix, `n = 40` Slots)

| Method | `TP Hit` | `TP Prec` | `Curriculum Prec` | `Cross-Chapter Leak` ↓ | `Aspect Cov` | `P2 Cov` | `Gap Acc` | `FPAR` ↓ |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `flat_bm25` | — | — | 0.425 | 0.000 | 0.250 | 0.000 | 0.000 | 1.000 |
| `flat_hybrid` | — | — | 0.457 | 0.000 | 0.250 | 0.000 | 0.000 | 1.000 |
| `tp_bm25` | 1.000 | 0.563 | 0.855 | 0.000 | 1.000 | 0.857 | 0.875 | 0.125 |
| `tp_hybrid` | 1.000 | 0.417 | 0.855 | 0.000 | 1.000 | 0.857 | 0.750 | 0.125 |
| **`tp_structured`** | **1.000** | **0.719** | **0.903** | **0.000** | **1.000** | **0.857** | **0.875** | **0.125** |

---

## 3. E-R3 — Continuous & Quantitative Parameter Sweeps (`n = 64`)

| Parameter | Sweep Range | Empirical Optimum | Key Trade-off Observed |
| :--- | :--- | :--- | :--- |
| `hybrid_alpha` ($\alpha$) | `[0.00, 1.00]` (step `0.05`) | **$\alpha^* = 0.65$** | Peak `nDCG@5 = 0.8879`, `F1@5 = 0.5590`, lowest `Cross-Leak@5 = 0.1200`. |
| `min_relevance_score` ($\tau$) | `[0.00, 0.95]` (step `0.05`) | **$\tau^* = 0.70$** (`F1`) | Boosts `F1@5` `0.559 → 0.663`, cuts `Contam@5` `0.572 → 0.345` (`4%` False Gap). Forcing `FPAR = 0` requires $\tau = 0.90$, collapsing `Recall@5` to `0.302` (`40%` False Gap) due to per-query min-max `bm25/max_bm25` inflation on out-of-curriculum traps. |
| `bm25_b` ($b$) | `[0.00, 1.00]` (step `0.10`) | **$b^* = 1.00$** | Monotonic gain: `nDCG@5` rises from `0.7773` (`b=0`) to `0.8470` (`b=1`). |
| `top_k` ($k$) | `{1, 2, 3, 5, 8, 10}` | **`k = 5`** (balanced) | `k=1 → 10` raises `Recall@k` `0.487 → 0.955` but raises `Cross-Leak@k` `0.000 → 0.241` and context size `11.2×` (`137 → 1,533` chars). |

---

## 4. E-R4 — Live Ablation: `has_rag = False` vs. `True` (`12` Exams / `252` Questions)

*Model:* `nghi/claude-haiku-5.5` (lowest-cost model passing ASTRA v2 `Composer` contracts; `haiku-4.5` failed `P3` `numerical_precision_v1`, and `sonnet-4.6` at ~3× cost hit the same upstream `p2.py`/`variation_table.py` quirks).

### Layer 1 — Strict End-to-End Pipeline Completion
- **Completed E2E:** `3 / 12` (`25.0%`: `case_01` `2/3 rag_off`, `1/3 rag_on`; `case_02` `0/6`). **6 / 9 failures** occurred at upstream `Solver P3` because `SolverAgent` appended units/`%` (e.g., `"65,91%"`, `"64,00 m³"`) and `numerics.py:verify_final` raised a misleading `"never floats"` error.
- **Complete E2E pair (`case_01/rep_101`):** `rag_on` improved Blind Solver agreement (`L0` and `L1`) from `17/22 → 20/22` (`+3` items), using `-14,577` fewer tokens and `-75.25s`.

### Layer 2 — Composer-Stage + Section Blind Solver + Automated Blind Judge (`6 / 6` Pairs, `252` Questions)

| Metric (`126 rag_off` vs. `126 rag_on`) | `rag_off` | `rag_on` | Paired $\Delta$ (`on - off`) |
| :--- | ---: | ---: | ---: |
| `P1 Blind Solver Agreed (/12)` *(144 MCQ)* | 11.67 ± 0.52 | **12.00 ± 0.00** | **`+0.33 ± 0.52`** |
| `P2 Blind Solver Agreed (/4)` *(9 exams, 3 pairs)* | 2.00 ± 0.82 | **3.20 ± 0.84** | **`+0.67 ± 1.15`** |
| `Provenance Coverage` | 0.0000 | **1.0000** | **`+1.0000`** |
| `Stem Diversity` / `OOS Lexical Hits` | 0.9877 / 0.00 | 0.9875 / 0.00 | `-0.0002` / `0.00` |
| `Composer R1 Tokens` *(marginal Haiku ref cost)* | 58,390.5 | 79,680.8 | `+21,290.3` (~`+652 VNĐ`/exam) |
| Blind Judge* `Level-Aligned` (All / `case_02`) | 80.68% / 81.06% | **84.85% / 89.39%** | **`+4.17%` / `+8.33%`** |
| Blind Judge* `Math Soundness` (All) | 89.86% | **90.91%** | **`+1.04%`** |
| Blind Judge* `Curriculum Faithfulness (0–2)` (`case_02`) | 1.8977 | **1.9545** | **`+0.0568`** |

*\*Labeled `automated_blind_llm_judge_not_human_gold` (same-family `haiku-5.5` judge on anonymized `BLIND-01..12.json`; requires human review before claiming gold-standard accuracy). Local `xelatex` reported `compile_failed` on both arms due to missing MiKTeX `babel-vietnamese`.*

---

## 5. Verification & Key Engineering Takeaways

- **CI gates green:** `pytest -q` (`701 passed, 7 subtests`), `ruff check` (`0` errors), `ruff format --check` (`267 files`), `scripts/check_repository.py` (`0` secrets/artifacts).
- **4 upstream issues uncovered for follow-up PRs:** (1) per-query min-max `bm25/max_bm25` trap inflation + missing subject check in `matrix_retriever.py` (`MTX_40`); (2) `SolverAgent` P3 unit/`%` suffix + misleading `verify_final` error (`6/9` E-R4 failures); (3) `p2.py:79` regex falsely blocking Vietnamese *"sai khác"*; (4) `variation_table.py` `break`-vs-`"gap"` ambiguity.
