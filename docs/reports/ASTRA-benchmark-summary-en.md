# ASTRA · Concise Benchmark Summary by Model (1 Table per Model)

> **Conventions:** All figures below are **empirically measured** from recorded run receipts (question-level `/66`, 22 questions/exam × 3 runs).
> - **v2 (Targeted Loop):** End-to-end measurement from Composer across 3 seeds (`101, 202, 303`); the loop attributes Solver vs. Writer faults and performs **targeted repair**.
> - **v1 (Legacy Loop):** Measured **post-Composer** on the same 3 frozen drafts D1–D3 (fixed original key: `53/66 = 80.3%` correct questions, `13` wrong); the loop is **alert-only** and does not modify keys.

---

## 1. Claude Haiku 5.5 — New Architecture (v2 · Targeted Loop, End-to-End 3 Seeds)

| Stage | Format + PDF | Correct / 66 | Accuracy | Wrong | Wrong Flagged | Correct Flagged (FP) | Mean Time (s/run) | Mean Tokens / Run |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1. Baseline (3-seed ref) | 100% (3/3)* | 50/66 | 75.8% | 16 | — (no Solver) | — | 93.3 ± 17.9 | 9,792 ± 228 |
| 2. Sequence (Loop=0) | 100% (3/3) | 55/66 | 83.3% | 11 | 10/11 (90.9%) | 4 | 182.6 ± 11.9 | ≥ 126,372 |
| 3. Parallel (Loop=0) | 100% (3/3) | 63/66 | 95.5% | 3 | 2/3 (66.7%) | 1 | 148.4 ± 26.8 (-18.7%) | 139,002 ± 12,973 |
| 4. Sequence + Targeted Loop | 100% (3/3) | 65/66 | 98.5% | 1 | 1/1 (100%) | 2 | 223.8 ± 38.7 | ≥ 144,887 |
| **5. Parallel + Targeted Loop** | **100% (3/3)** | **65/66** | **98.5%** | **1** | **1/1 (100%)** | **0** | **186.2 ± 28.1 (-16.8%)** | **161,344 ± 14,327** |

*\*Under v2's strict exact-fraction calculation schema (`retries = 0`), single-shot Baseline passed only 1/3 seeds (seed 101: 17/22, 74.3s, 12,049 tokens); seeds 202 and 303 were rejected by the contract validator.*

---

## 2. Claude Haiku 5.5 — Legacy Architecture (v1 · Post-Composer, Alert-Only Loop)

| Stage | Format + PDF | Correct / 66 | Accuracy | Wrong | Wrong Flagged | Correct Flagged (FP) | Mean Time (s/run) | Mean Tokens / Run |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1. Baseline (full-flow) | 100% (3/3) | 57/66 | 86.4% | 9 | — (no Solver) | — | 94.1 ± 0.9 | 28,832 ± 6,760 |
| 2. Sequence (Loop=0) | 100% (3/3) | 53/66 | 80.3% | 13 | 13/13 (100%) | 4 | 124.8 ± 26.9 | 51,379 ± 7,805 |
| **3. Parallel (Loop=0)** | **100% (3/3)** | **53/66** | **80.3%** | **13** | **13/13 (100%)** | **2** | **60.7 ± 2.9 (-51.4%)** | **45,931 ± 1,780** |
| 4. Sequence + Loop (v1) | 100% (3/3) | 53/66 | 80.3% | 13 | 13/13 (100%) | 7 | 175.4 ± 30.1 | 60,297 ± 7,958 |
| 5. Parallel + Loop (v1) | 100% (3/3) | 53/66 | 80.3% | 13 | 13/13 (100%) | 8 | 111.5 ± 7.9 (-36.4%) | 54,820 ± 1,936 |

---

## 3. Claude Haiku 4.5 — Legacy Architecture (v1 · Post-Composer, Alert-Only Loop)

| Stage | Format + PDF | Correct / 66 | Accuracy | Wrong | Wrong Flagged | Correct Flagged (FP) | Mean Time (s/run) | Mean Tokens / Run |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1. Baseline (full-flow) | 33.3% (1/3) | 18/22* | 81.8%* | 4* | — (no Solver) | — | 42.9 ± 38.8 | 25,975 ± 4,708 |
| 2. Sequence (Loop=0) | 100% (3/3) | 53/66 | 80.3% | 13 | 12/13 (92.3%) | 7 | 108.9 ± 3.0 | 47,551 ± 2,817 |
| 3. Parallel (Loop=0) | 100% (3/3) | 53/66 | 80.3% | 13 | 13/13 (100%) | 6 | 65.6 ± 7.9 (-39.8%) | 48,035 ± 4,045 |
| 4. Sequence + Loop (v1) | 100% (3/3) | 53/66 | 80.3% | 13 | 13/13 (100%) | 9 | 157.7 ± 5.8 | 56,924 ± 3,147 |
| 5. Parallel + Loop (v1) | 100% (3/3) | 53/66 | 80.3% | 13 | 13/13 (100%) | 9 | 114.6 ± 11.0 (-27.3%) | 56,838 ± 4,137 |

*\*Computed over the 1 passing Baseline exam; the other 2 runs failed schema validation.*

---

## 4. Claude Opus 5.5 (`effort = medium`) — Legacy Architecture (v1 · Post-Composer, Alert-Only Loop)

| Stage | Format + PDF | Correct / 66 | Accuracy | Wrong | Wrong Flagged | Correct Flagged (FP) | Mean Time (s/run) | Mean Tokens / Run |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1. Baseline (full-flow) | 0% (0/3) | — | — | — | — (no Solver) | — | 142.0 ± 85.2 | 28,640 ± 8,580* |
| 2. Sequence (Loop=0) | 100% (3/3) | 53/66 | 80.3% | 13 | 12/13 (92.3%) | 4 | 137.9 ± 30.7 | 68,455 ± 16,116 |
| 3. Parallel (Loop=0) | 100% (3/3) | 53/66 | 80.3% | 13 | 12/13 (92.3%) | 8 | 84.1 ± 30.8 (-39.0%) | 69,946 ± 5,862 |
| 4. Sequence + Loop (v1) | 66.7% (2/3) | 39/44* | 88.6%* | 5* | 5/5 (100%)* | 5* | 168.0 ± 18.4 | 69,976 ± 175 |
| 5. Parallel + Loop (v1) | 100% (3/3) | 53/66 | 80.3% | 13 | 12/13 (92.3%) | 10 | 129.6 ± 33.4 (-22.9%) | 80,783 ± 6,090 |

*\*Baseline tokens are averaged over the 2 runs with reported usage (`rep-2` timed out); `Sequence + Loop (v1)` covers the 2/3 completed drafts (D1 & D3 = 44 questions, 5 original errors) because D2 timed out at 240.0s.*

---

## 5. Why Opus 5.5 Timed Out (2 of 15 Runs)

1. **Occurred exclusively on heavy full-exam 1-shot requests (22 questions / 34 items):** `0/36` section-split requests (`P1/P2/P3`, 13–50s/call) timed out; both timeouts (`2/2`) occurred on monolithic full-exam calls (`Baseline rep-2` and `Sequence Recheck D2`).
2. **Non-streaming HTTP POST through NxAPI proxy (`api.nghimmo.com`):** ASTRA sends non-streaming `POST /v1/messages` requests waiting for the complete JSON payload; when upstream/proxy stalls or drops the socket mid-generation, the client receives zero bytes (`http_status: null`, `usage: null`) until hitting the **240.0s** timeout ceiling.
3. **Duplicate-billing safeguard (`outcome_uncertain: true`):** On `provider_timeout`, `RecordingProvider` intentionally suppresses automatic retries to prevent double billing when upstream completion status is unknown.

---

## 6. Key Takeaway
- **Optimal overall configuration:** **Claude Haiku 5.5 · `Parallel + Targeted Loop (v2)`** — achieves **100% Format + PDF (3/3)**, **98.5% Accuracy (65/66)**, **0 FP**, catches **1/1** remaining error, and runs **16.8% faster** than `Sequence + Targeted Loop` (`186.2s` vs. `223.8s`).
- **Source material:** The consolidated report and per-configuration run logs are referenced by the supplied summary. See [benchmark optimization and loop comparison](BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md) for the related methodology tracked in this repository.
