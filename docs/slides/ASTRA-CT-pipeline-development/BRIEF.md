# ASTRA — Exam Creation and generation/verification reasoning

Read the latest user instruction from this conversation and the original material in ../ASTRA-CT-revision-inputs/VERBATIM-USER-INPUTS.md. Baseline is Downloads/Group1.pptx; ASTRA_Final_Classroom_EN.pptx is evidence/assets only. English slide content/notes, ASTRA-only. Root owns the shared Drive PPTX and publishes checked pieces incrementally; workers write owned draft/evidence files only.

## Latest structural change

Keep Create Exam closed in the high-level overview. Only when zooming into Exam Creation, split it into (a) Planner / Knowledge Retrieval and (b) Generation and Verification Pipeline. Then focus on the latter. Preserve the shared ExamModel and teacher workspace/assistant as spanning responsibilities. The five final functions emerge progressively; do not list all internal parts before their motivation. Each slide needs a specific title, explicit connecting description, takeaway and transition. Reuse a locator diagram to show where we are.

## User's proposed chain — fact-check before treating as observations

- First obvious option: one model generates the whole paper in one call. Discuss context/format/accuracy limitations, then explicitly say it was not chosen. Use actual baseline benchmarks with scope.
- A user often responds to AI with generic 'not good', 'refine', 'make it better', 'make no mistakes'. Consider a loop that repeats such generic prompts; fact-check whether random selection is a real recorded strategy. It is rejected as final design. Do not equate generic/random prompting with research using structured feedback.
- Recognize the exam-committee pattern. State the functions precisely, bound to formal examination production rather than every classroom exam. Derive multi-agent separation of responsibilities.
- Composer, Blind Solver, Illustrator, Reviewer plus deterministic checks and teacher approval. For each: expected job -> required context -> why each context item is needed -> information deliberately withheld -> output/check. Trace actual ASTRA code/contracts, not invented role names.
- Composer may know the intended answer while constructing the item. The solver must receive only student-visible information and fresh solving instructions, not the proposed key or private authoring context. Illustrate omitted conditions concretely. A disagreement is evidence to investigate, not proof the Composer is wrong.
- User proposes a context x model 2x2: same/different verification context and same/different base model. Search actual evidence. Do not invent cells, claim context dominates, or attribute a universal different-model rule to OpenAI/Anthropic. Clearly define whether answers are hidden in each condition.
- Search the claimed 10% error at batches of30 over1000+questions and the claim that a small Composer is sufficient for individual items. Separate supplied observations from located benchmark evidence; no unsupported measured claim in deck.
- Finish with the sequential algorithm, then improve scheduling by analogy with CPU instruction pipelining. Preserve per-section dependencies (draft -> required visuals/validation -> blind solve). Overlap independent sections/groups; do not split shared-stimulus groups or suggest parallelizing dependent work within one question. Distinguish throughput from whole-exam latency and use actual benchmark timing.

## Concrete illustration requested

User supplied Downloads/IMG_A644E4840805-1.jpeg and IMG_6532FC60B2AB-1.jpeg about authoring metacontext and blind student solving. Treat them as conceptual claims to check, not measured evidence. Suggested constructed case: author intended x>0, printed 'solve x^2=9' with options3 and-3. The key can prefer3 from hidden context while the student-facing item has two valid options. The solver should flag ambiguity; it can also make mistakes, so Reviewer attributes fault. Label constructed examples accurately.

## Evidence available

ASTRA source/report objects under /Users/huynguyen/Documents/ASTRA; working checkout may be stale. Use pinned objects and identify exact versions, no fetch/write/deploy/provider calls. Existing technical workflow package is at /Users/huynguyen/Documents/ASTRA/tmp/astra-workflow-delivery-2026-11-30-reviewed. Prior Input/CT reading artifacts are in ../ASTRA-CT-revision-inputs. No private credentials/account_session.json.

Preliminary primary public sources (root is fact-checking): Self-Refine, arXiv2303.17651, uses the same underlying model with structured feedback; OpenAI Finding GPT-4's mistakes with GPT-4 (27June2024) describes CriticGPT, not a universal ban on same-family evaluation; Anthropic Building effective agents describes evaluator-optimizer and parallelization; Cambridge Code of Practice and Reviser roles document multi-person formal paper production. No numerical result transfers to ASTRA.

## Owned outputs

Context researcher: pipeline-context-evidence.md + agent-context-matrix.md.
Benchmark auditor: pipeline-claim-audit.md + verified-benchmark-table.md, include not-found claims.
Story writer: pipeline-story-en.md + scheduling-diagram-brief.md, first reviewable chunks early.
