# ASTRA RAG Retrieval & MAS-Handoff Evaluation Suite

This directory holds:
1. `gold_queries.jsonl`: the deterministic benchmark query set for free-text curriculum and exam retrieval (`rag_workflow/eval.py`).
2. `toan_thpt_acceptance.json`: the **Toán THPT MAS-Handoff Acceptance Suite** (`P1`, `P2` with `a..d` levels, `P3`, `VDC` policies, and missing-data gaps) plus the 22-question sample exam matrix verification.

## Design & Privacy Rules

- **Zero source text:** `gold_queries.jsonl` and `toan_thpt_acceptance.json` store only query/matrix specifications, expected status/gap/warning codes, `topic_pack_id` / `unit_id` / `source_locator` identifiers, and question boundary labels (`Câu N`). No copyrighted textbook or exam text is copied into these files.
- **Automated corpus verification (`auto-corpus-check-v1`):** Before scoring any retrieval mode, `verify_gold_queries()` checks every `relevant` locator and `relevant_passages` question label (`Câu N`) against the loaded corpus snapshot and raises an error if any locator or question label is missing.
- **Dev vs. Held-out Split:** Queries in `gold_queries.jsonl` are partitioned into `dev` (17 queries) and `heldout` (18 queries) across `curriculum`, `exam`, and `guardrail` gap checks.

## Reproduce the held-out retrieval result

For course reviewers, these local checks exercise the retrieval evaluator with
synthetic fixtures and the pinned E-R1 corpus. They require no model API key.

From the repository root, use Python from the project environment. For a
standalone Windows setup, run `py -3.11 -m venv .venv` first.

```powershell
$astraPython = '.\.venv\Scripts\python.exe'
$astraCorpus = '8b8fb7b09182b3d9d1eee0b95818027f52ab004d'

& $astraPython -m rag_workflow.eval --demo --mode all --out runs/submission-verification/rag-fixture.json
& $astraPython -m rag_workflow.eval --existing --corpus-ref $astraCorpus --gold eval/gold_queries_rag_v2.jsonl --mode benchmark --split heldout --out runs/submission-verification/rag-heldout.json
```

If the pinned commit is missing locally, run `git fetch origin staging/rag`
before the held-out command. The evaluator reads the named commit without
checking out that branch.

| Check | Observed at `10a55ba` |
| --- | --- |
| Synthetic fixtures | 10 queries, including 1 expected gap. All three modes achieved Recall@5 of 1.0000 on the 9 queries with relevant evidence and correctly rejected the gap. |
| E-R1 held-out retrieval | 32 scored queries, including 7 expected gaps. Hybrid Recall@5 was 0.9253 and nDCG@5 was 0.9027 on the 25 queries with relevant evidence. Hybrid correctly rejected 5 of the 7 gaps. |

Both outputs reported `verification.status` as `verified`. In the held-out
receipt, `verification.total_queries` counts all 64 validated labels.
`modes.hybrid.overall.queries` gives the 32 scored queries after filtering.
The hybrid ranking scores round to the values in the [published E-R1 summary](../docs/reports/RAG_BENCHMARK_SUMMARY.md#1-e-r1--retrieval-method-isolation-flat-multi-subject-n--64--32-held-out-k--5).
The commands cover fixture evaluation and the E-R1 held-out rankings. The
matrix, parameter sweeps, and live exam ablation are documented separately in
[the full RAG report](../docs/reports/RAG_BENCHMARK_REPORT.md).

## Running the Benchmarks

```powershell
# 1. Run the Toán THPT MAS-handoff acceptance suite (8 cases + 22-question sample matrix)
python -m rag_workflow.eval --acceptance --out runs/eval-toan-acceptance.json

# 2. Evaluate all 3 modes (hybrid, bm25, embedding) on the existing staging corpus
python -m rag_workflow.eval --existing --mode all --out runs/eval-existing.json

# 3. Evaluate held-out split only
python -m rag_workflow.eval --existing --mode all --split heldout

# 4. Evaluate on synthetic demo fixtures (used in CI)
python -m rag_workflow.eval --demo --mode all
```
