# ASTRA final presentation and benchmark evidence

For the ASTRA team and course reviewers.

- [Final presentation](FINALL.pptx), [benchmark slides 15–17](ASTRA_Slides_15-17_Combined_Benchmark.pptx), and [chatbot design slides](ASTRA_Chatbot_Design_Updated_EN.pptx)
- [Model comparison](../../reports/ASTRA-benchmark-summary-en.md), [blind-solver pilot](../../reports/ASTRA-Blind-Solver-Benchmark-EN.md), and [RAG results](../../reports/RAG_BENCHMARK_SUMMARY.md)
- [Conversational agent evaluation](../../reports/ASTRA-Agent-Benchmark-EN.md), [chatbot summary](../../reports/ASTRA-chatbot-benchmark-summary-en.md), and [design decisions and evidence (Vietnamese)](../../reports/ASTRA_Flow_Thinking_Benchmark_VI.md)
- [Benchmark results workbook](../../reports/benchmark-evidence/ASTRA_Bench_Results.xlsx) and [chatbot benchmark workbook](../../reports/benchmark-evidence/ASTRA_Chatbot_Benchmark.xlsx)

## Benchmark claims and sources

| Where to look | Result and scope | Evidence |
| --- | --- | --- |
| Benchmark companion, slides 15–17 | The parallel Composer arm had a median successful runtime of 30.0 s versus 42.4 s for the sequential arm. Each completed 3/3 runs with Gemini 3.7, a 22-question THPT Math blueprint, and RAG, cache, retries, and repair disabled. | [Companion slides 15–17](ASTRA_Slides_15-17_Combined_Benchmark.pptx) |
| Final presentation, slide 48 | The Haiku 5.5 v2 sequential arm went from 55/66 correct before targeted repair to 65/66 after it. The parallel arm without repair scored 63/66. Each denominator covers three 22-question THPT Math seeds. | [Model comparison, Haiku 5.5 v2](../../reports/ASTRA-benchmark-summary-en.md#1-claude-haiku-55--new-architecture-v2--targeted-loop-end-to-end-3-seeds) |
| Blind-solver pilot | One solver and two solvers each caught 24/24 injected key errors with 0/24 false flags on valid keys. The 24 synthetic text-only questions came from 6 of 10 scheduled exam pairs with two valid solver responses. | [Pilot results](../../reports/ASTRA-Blind-Solver-Benchmark-EN.md#results) |
| RAG evaluation, E-R1 and E-R4 | Hybrid reached Recall@5 of 0.925 over 25 evidence-bearing queries in the 32-query held-out split. The separate live ablation completed 3/12 runs end to end. Its 252-question draft-stage analysis used an automated judge. | [RAG results](../../reports/RAG_BENCHMARK_SUMMARY.md) · [Local E-R1 replay](../../../eval/README.md#reproduce-the-held-out-retrieval-result) |
| Final presentation, slides 61 and 63, and chatbot design, slide 7 | Direct selection completed 27/38 matched objectives, LLM-first 34/38, and hybrid 30/38. Two additional planned objectives were omitted from all three matched columns after LLM-first transport timeouts. Reported costs use estimated gateway conversion. | [Matched V3 comparison (Vietnamese)](../../reports/ASTRA_Flow_Thinking_Benchmark_VI.md#2-benchmark--so-sánh-cùng-tác-vụ-và-cùng-phiên-bản-ứng-dụng) |
| Chatbot design, slide 8 | Both entry paths completed 12/12 matched scripted tasks. Chat used 12 counted actions and direct UI used 17. Timing excludes human reading, thinking, and typing. | [Matched interaction benchmark](../../reports/ASTRA-chatbot-benchmark-summary-en.md#5-chat-agent-vs-direct-ui--practical-interaction-value) |
| Chatbot controlled browser benchmark, L2 | 79/83 adjudicated scenarios passed out of 120 planned. Four failed and 37 were unresolved. The run used controlled browser fixtures and zero paid provider calls. | [L2 report](../../reports/ASTRA-chatbot-benchmark-summary-en.md#2-pinned-hybrid-agent--controlled-browser-benchmark-l2) · [Workbook, Dashboard → L2](../../reports/benchmark-evidence/ASTRA_Bench_Results.xlsx) |

Use the matched task counts to cite the failure rates on slide 63. Against
direct selection’s 11 failures, LLM-first recorded 4 (63.6% fewer) and hybrid
recorded 8 (27.3% fewer). The failure-reduction percentages printed beneath
the slide’s table differ from those counts.
