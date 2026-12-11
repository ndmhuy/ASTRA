# ASTRA: Planning and grounded retrieval — six-slide author fragment

First substantive draft, 1 December 2026. English only. The fragment starts when
the previously closed Create Exam box is opened. All diagrams, text and charts
are native editable PowerPoint objects in the supplied r05 template. No source
deck, shared pending deck or Drive file is modified.

## P1 — Plan coverage before asking AI to write

Purpose: open Create Exam progressively into Planning + Retrieval, then
Generation + Verification, while locating the shared Exam Model.

Connection: Input Processing has returned usable content, addressed requirements
and explicit gaps. Now decide what each question must test before wording it.

Considered alternative: pass a whole topic and sample paper directly to a writer;
this gives no explicit coverage target for checking the resulting paper.
Decision: record an addressed coverage plan, then attach relevant evidence to the
items before generation. Preserve group/shared-stimulus dependencies, scores and
the user’s fixed requirements. A common schema does not make questions independent.

Example: an illustrative excerpt from an exam plan allocates I.1 to applying a
probability rule and I.2 to its complement. It uses the same urn stimulus rather
than making each question a disconnected task. This is a conceptual miniature,
not a captured planner result or a claim of a supported two-question app route.

Visible pattern: “Both planned questions use the same experiment but test
different operations.” Shared experiment -> retain a common stimulus; different
operations -> retain an objective per question. This explains abstraction and
decomposition rather than merely naming them.

Takeaway: plan requirements and dependencies first; wording comes later.
Transition: which source evidence should accompany each planned question?

Scope: user’s intended planning model, not a new runtime-acceptance claim.
Pinned review-evidence says the main ASTRA upload route uses saved reference text;
the MAS-to-request planner adapter at 3220e4e was branch-only at 1ace642. Do not
show a source-to-MAS-to-main-UI execution path as already observed. Sources:
VERBATIM-USER-INPUTS.md:635–688 and RECONCILED-READING.md:§§3–4;
review-evidence.md main/branch boundary. No new model calls.

Speaker note: “Open the box only now. The Exam Model is the shared description
of the paper. It is not an extra service call between every pair of stages.”

## P2 — Retrieve complete evidence for the question being written

Purpose: explain selection and source lineage, not merely say that retrieval is
present. A request can find relevant words while omitting a condition or a shared
stimulus. The chosen packet must keep source identity and its useful boundaries.

Considered alternative: fixed-size snippets regardless of document structure.
Design decision: keep relevant passage/question boundaries and select evidence
against the planned task, with source identity and explicit unresolved conditions.
The source-boundary rationale was supplied by the user, not measured here as a
fixed-chunking ablation. Retrieval metrics come on P3/P4.

Example, entirely synthetic: source illustration A, section 2, states that
replacing a ball restores the original composition and makes repeated draws
independent. The selected packet retains the with-replacement condition and the
3-red/2-blue stimulus. A without-replacement example is rejected for this slot,
because multiplying the same 3/5 twice would no longer be valid.

Packet: I.1; operation P(RR); stimulus 3R/2B, replace each draw; evidence locator
“Illustration A §2”; text of the independence rule. The illustrative packet is
not a real corpus item or observed request. The worked calculation is 9/25.

Pattern -> abstraction: both items refer to the same conditions, so keep those
conditions with the evidence; set aside source-page decoration, not its meaning.
Decision -> handoff: send the matching scoped evidence, not an unlocated citation.

Takeaway: relevant evidence includes conditions and provenance, not just keywords.
Transition: can an author find it without knowing the library’s labels?

Scope: source inspection at ASTRA dda6666/1ace642 supports part-slot RAG selection;
untagged supplementary references may still reach all parts. This diagram is a
design illustration, not proof that every uploaded file is semantically filtered.
Source: VERBATIM-USER-INPUTS.md:679–688; review-evidence.md E7;
ASTRA src/exam_baseline/thpt/agents.py:677–690. No fabricated source claim.

## P3 — Topic-first search removes a label barrier

Purpose: make the alternative, fair baseline and demonstrated benefit explicit.

Old route: choose a collection, then provide subject/grade and scope labels.
Changed route: search the topic across supported collections; optional source
filters remain. ASTRA commit 2bdb0ff records this change.

User-supplied matched replay: 31 known-answer queries; same corpus, hybrid ranking,
k=5, relevance targets and collection filters. With topic-only wording the old
label-required version hits 1/31 (27 missing_subject + 3 missing_grade). Topic-first
hits 31/31. With its original correctly labeled wording, the old version also hits
31/31. Therefore the supported benefit is lower required label burden, not an
improvement in the maximum hit rate. A hit means at least one expected relevant
result appears in the first five; do not call it complete-reference recall.

Takeaway: users can name the topic instead of knowing the library’s taxonomy.
Transition: finding the topic still does not ensure a complete writing packet.

Scope: result supplied in the benchmark brief/results.txt reproduced in
VERBATIM-USER-INPUTS.md:806–828. Not independently replayed for this fragment;
the underlying local receipts were not opened. Old a8c338b4; new 2bdb0ff6;
corpus 8b8fb7b0. No general search guarantee or answer-accuracy claim.

## P4 — Topic Packs provide a fuller writing packet

Purpose: separate a hit from useful coverage for authoring a constrained item.

Alternative: flat hybrid chunks. Decision evaluated: structured Topic Packs
collect curriculum knowledge, question patterns, examples and common mistakes.
E-R2 reports curriculum precision 0.4570 -> 0.9032, displayed rounded as
45.7% -> 90.3%. For each case, count retrieved curriculum IDs matching expected
prefixes, then average across the 31 positive cases with those expected labels.
The suite has 40 cases total: 32 positive and 8 gap/out-of-scope cases; one
positive lacks the curriculum-prefix gold required for this metric.

The separate aspect-completeness measure rises from 1/4 (25%) to 4/4 (100%).
This measures expected packet components, not expert-verified pedagogical quality.
Trade-off: mean supplied context is ~269 -> ~8,588 characters in the reported
configuration. Structured retrieval still incorrectly admits one of eight gap
cases: a nuclear-physics query in the Math suite. Larger context and other
configuration differences are part of the comparison, not isolated pack causality.

Takeaway: measure useful source coverage, and report context size and false admits.
Transition: even complete source packets can produce near-identical questions.

Scope: pinned ASTRA 83c2263 / 1ace642,
docs/reports/RAG_BENCHMARK_REPORT.md §3, eval/matrix_benchmark_toan.json,
rag_workflow/eval_ofat.py:266,376,427; independently inspected denominator in
review-evidence.md E1. No new replay. Retrieval precision is not exam correctness.

## P5 — Control variation across compatible dimensions

Purpose: make mutation a constrained planning decision rather than another word
for option shuffling. The user’s rationale was that more sample questions alone
may increase context and still encourage imitation. No controlled ASTRA comparison
establishes that the proposed approach is superior; keep this as design rationale.

Illustrated pattern: both 3R/2B and 4R/1B versions of “two red, with replacement”
use the same multiply-probabilities step. Changing numbers alone does not change
the main reasoning family. Preassign compatible dimensions: knowledge scope,
reasoning operation, representation/context and sampling conditions. Keep the
planned learning objective fixed unless the plan explicitly authorizes a change;
do not freely combine every value in a Cartesian product.

Concrete example: from an urn with 3 red and 2 blue balls, draw twice with
replacement. Base P(both red)=9/25. Numerical variant 4R/1B gives 16/25 but keeps
the method. Task variant “at least one blue” gives 16/25 by a complement. Removing
replacement gives P(both red)=3/10 and changes the dependency/required method.
The latter two may require a different addressed objective, not silently replace
a fixed direct-probability slot. These are authored examples, not generated outputs.

Takeaway: vary an authorized dimension; recompute and recheck every affected answer.
Transition: who supplies enough valid candidate variations without manual exhaustion?

Scope: design proposal from VERBATIM-USER-INPUTS.md:855–882. No ASTRA semantic
diversity/novelty, duplicate-rate or author-time benchmark found in the evidence
note; no claim of a deployed mutation system. No evidence from another product
is presented as ASTRA runtime evidence. Scores/probabilities checked directly.

## P6 — Use LLMs to propose, then verify variants

Purpose: answer the manual variant-library bottleneck with an explicit boundary.

Considered approaches: author every possible variant by hand; add many more
complete examples; or ask the LLM to propose variants from one allowed instruction
packet. Decision rationale: LLM proposal reduces the manual work that the design
requires upfront, but no measured labor saving or quality gain is claimed.
The open hypothesis is less manual candidate drafting, not less verification.

Concrete inverse candidate: five balls, unknown red count r; with replacement,
P(two red)=9/25; find r. Domain r is an integer 0..5, and (r/5)^2=9/25 gives r=3.
The reverse-direction objective must be authorized in the plan. Acceptance checks
preserve original source/rights and stated conditions, verify the calculation and
uniqueness, check the plan and near-duplicate reasoning, then run independent
solving before user review. An invalid or unverified candidate is not published.

Takeaway: automate candidate drafting, not the definition of what counts as valid.
Transition: Generation + Verification now receives planned constraints and
selected evidence; the next fragment explains roles, checks, repair and benchmarks.

Scope: unmeasured design proposal, not an implemented ASTRA efficacy claim. Future
matched experiment should compare manual/rule-based/LLM/hybrid candidates on the
same plan and source: valid accepted candidates, expert answer correctness,
reasoning-family coverage, near duplicates, revision time and processing cost.
The supplied pipeline DOCX concerns a different generation/repair experiment;
its 65/66 must not be used as a mutation/augmentation result.

## Evidence handoff

- User authority: opening-r05/BRIEF.md and LATEST-FLOW-AND-VISUALS.md; original
  revision-inputs/VERBATIM-USER-INPUTS.md, especially lines 679–688,806–834,855–882.
- Denominator and runtime boundaries: slides/review-evidence.md E1/E7 and
  main/branch source-inspection ledger. The retained input evidence note is
  background only; non-ASTRA history is excluded from the visible slides.
- Pipeline supplied benchmark: pipeline-development/benchmark-supplied-docx.txt,
  benchmark-docx-crosscheck.md and verified-benchmark-table.md. These establish
  evidence discipline and the later pipeline transition; no repair score is
  relabeled as retrieval or diversity evidence.
- Scope: native diagram/chart authoring and arithmetic/source inspection only;
  no app/model/benchmark run, deployment, independent expert scoring or Drive write.
