#!/usr/bin/env python3
"""Six editable ASTRA planning/retrieval slides; actual r05 supplied template.

Run: /private/tmp/astra-ct-pptx-venv/bin/python <this file>
Only the sibling planning-fragment.pptx and planning-story.md are written.
Evidence is reported, not a new model/benchmark run. Diagrams are native shapes;
two numerical comparisons use native editable charts. No private input/Drive I/O.
"""
from __future__ import annotations

from collections import Counter
from functools import lru_cache
import importlib.util
import json
from pathlib import Path
import re
import subprocess

from PIL import ImageFont
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_TICK_MARK
from pptx.enum.text import MSO_AUTO_SIZE
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
HELPER = HERE.parent / "ASTRA-CT-opening-r05/template_helpers.py"
spec = importlib.util.spec_from_file_location("astra_template", HELPER)
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)

STORY = '''# ASTRA: Planning and grounded retrieval — six-slide author fragment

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
'''


@lru_cache(maxsize=12)
def font(size, bold=False):
    name = "Calibri:style=Bold" if bold else "Calibri"
    path = subprocess.check_output(["fc-match", name, "-f", "%{file}"], text=True)
    return ImageFont.truetype(path, round(size * 4))


def wrapped(text, width, size, bold=False):
    limit = width * 72 * .95
    f = font(size, bold)
    result = []
    for para in text.split("\n"):
        line = ""
        for word in para.split():
            attempt = line + (" " if line else "") + word
            if f.getlength(attempt) / 4 > limit and line:
                result.append(line)
                line = word
            else:
                line = attempt
        result.append(line)
    return result


def text(slide, value, x, y, w, ht, size=18, bold=False, color=h.INK,
         align="left", name=None):
    lines = wrapped(value, w, size, bold)
    linept = size * 1.18
    need = len(lines) * linept / 72 + .035
    minimum = 14 if size >= 14 else 11
    while need > ht + .015 and size > minimum:
        size -= 1
        lines = wrapped(value, w, size, bold)
        linept = size * 1.18
        need = len(lines) * linept / 72 + .035
    if need > ht + .015:
        raise ValueError(f"Text too high ({need:.2f}>{ht:.2f}): {value[:100]}")
    shape = h.add_text(slide, "\n".join(lines), x, y, w, ht, size, bold, color,
                       align=align, name=name)
    shape.text_frame.auto_size = MSO_AUTO_SIZE.NONE
    shape.text_frame.word_wrap = False
    for para in shape.text_frame.paragraphs:
        para.space_before = para.space_after = Pt(0)
        para.line_spacing = Pt(linept)
    return shape


def tag(slide, value, x, y, w, pillar="neutral", size=13):
    style = h.pillar_style(pillar)
    h.rect(slide, x, y, w, .34, style["tint"], None)
    text(slide, value, x+.08, y+.055, w-.16, .26, size, True, style["dark"])


def card(slide, label, body, x, y, w, ht, pillar="neutral", size=18):
    c = h.pillar_style(pillar)
    h.rect(slide, x, y, w, ht, c["tint"], None)
    text(slide, label, x+.17, y+.10, w-.34, .39, 18, True, c["dark"])
    text(slide, body, x+.17, y+.56, w-.34, ht-.64, size, color=c["dark"])


def caption(slide, value, y=5.57, size=12):
    text(slide, value, .62, y, 12.08, .42, size, color=h.MUTED)


def slide(prs, title, connection, pillar, idx, takeaway, transition, notes):
    s = h.add_slide(prs, title, connection, pillar, "L3", f"P{idx}", takeaway, transition, notes)
    return s


def chart(slide, cats, vals, x, y, w, ht, maximum=100):
    data = CategoryChartData()
    data.categories = cats
    data.add_series("Reported value", vals)
    chart = slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(x), Inches(y),
                                   Inches(w), Inches(ht), data).chart
    chart.has_legend = False
    chart.has_title = False
    chart.chart_style = 10
    plot = chart.plots[0]
    plot.gap_width = 70
    plot.has_data_labels = True
    labels = plot.data_labels
    labels.position = XL_LABEL_POSITION.OUTSIDE_END
    labels.font.name = "Calibri"
    labels.font.size = Pt(18)
    labels.font.bold = True
    labels.number_format = "0.0" if maximum == 100 else "0"
    plot.series[0].format.fill.solid()
    plot.series[0].format.fill.fore_color.rgb = h.rgb("0B7A5E")
    plot.series[0].format.line.fill.background()
    va, ca = chart.value_axis, chart.category_axis
    va.minimum_scale, va.maximum_scale = 0, maximum
    va.major_unit = 20 if maximum == 100 else 10
    va.tick_labels.font.name = ca.tick_labels.font.name = "Calibri"
    va.tick_labels.font.size, ca.tick_labels.font.size = Pt(12), Pt(16)
    va.tick_labels.font.color.rgb = ca.tick_labels.font.color.rgb = h.rgb(h.MUTED)
    va.major_tick_mark = ca.major_tick_mark = XL_TICK_MARK.NONE
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = h.rgb("E2E8F0")
    ca.reverse_order = True
    return chart


def build():
    prs = h.new_presentation()
    sections = re.split(r"(?m)^## (P[1-6] — .+)$", STORY)
    notes = {sections[i].split(" — ")[0]: sections[i]+"\n"+sections[i+1]
             for i in range(1, len(sections)-1, 2)}

    # P1: progressive opening, then addressed coverage example; no dense table.
    s = slide(prs, "Plan coverage before asking AI to write",
              "Create Exam opens here: plan what each question tests before drafting its wording.",
              "decomposition", 1,
              "Plan requirements and dependencies first; wording comes later.",
              "Next: which source evidence should accompany each planned question?", notes["P1"])
    tag(s, "INSIDE CREATE EXAM", .63, 1.96, 2.75, "decomposition")
    card(s, "Planning + Retrieval", "Question coverage + selected evidence", .65, 2.45, 5.45, 1.37, "decomposition", 19)
    h.add_arrow(s, 6.18, 3.08, 7.02, 3.08)
    card(s, "Generation + Verification", "Draft + independent solving + review", 7.12, 2.45, 5.55, 1.37, "neutral", 19)
    text(s, "Example plan excerpt — illustrative, not a recorded run", .67, 4.00, 11.9, .34, 16, True)
    card(s, "I.1 · apply a rule", "Two draws, with replacement: P(both red).", .65, 4.38, 4.22, 1.21, "abstraction", 16)
    card(s, "I.2 · use a complement", "Same experiment: P(at least one blue).", 5.04, 4.38, 4.23, 1.21, "abstraction", 16)
    text(s, "Shared stimulus\n3 red + 2 blue\nDo not split it away.", 9.59, 4.44, 2.92, 1.08, 17, True,
         h.pillar_style("decomposition")["dark"])
    caption(s, "Design model: common Exam Model spans both stages; the planner adapter was branch-only at the reviewed snapshot.", 5.64, 11)

    # P2: source choice is explained through conditions; selected packet is clear.
    s = slide(prs, "Keep the conditions with the selected evidence",
              "The plan states what to test; retrieval must preserve the rule and its conditions.",
              "abstraction", 2,
              "Relevant evidence includes conditions and provenance, not just matching words.",
              "Next: can authors find it without knowing the library’s subject/grade labels?", notes["P2"])
    tag(s, "ILLUSTRATION — NOT A REAL CORPUS ITEM", .65, 1.96, 5.05, "neutral", 12)
    card(s, "Candidate A · matches", "“Replace the ball after each draw.”\nThe composition stays the same; draws are independent.\nLocator: Illustration A, §2", .65, 2.48, 5.13, 2.40, "pattern", 18)
    card(s, "B · reject", "“Do not replace the first ball.”\nThe second-draw probability changes.\nDo not attach it to I.1 unchanged.", 6.07, 2.48, 3.40, 2.40, "neutral", 17)
    text(s, "Select by\nobjective +\nconditions", 9.80, 2.67, 2.63, 1.25, 22, True,
         h.pillar_style("abstraction")["dark"])
    h.add_arrow(s, 10.85, 4.04, 10.85, 4.55)
    h.rect(s, .65, 5.02, 12.02, .45, "FCEEDB", None)
    text(s, "Send I.1: 3R/2B + replacement + rule + source locator → P(RR) = 9/25", .80, 5.10, 11.7, .30, 16, True)
    caption(s, "Source inspection: RAG is selected by part/slot; untagged supplementary references can still reach every part.", 5.62, 11)

    # P3: native chart with the fair old-label baseline explicitly included.
    s = slide(prs, "Topic-first search removes a label barrier",
              "Replace required library labels with topic search and optional source filters.",
              "algorithm", 3,
              "The demonstrated gain is less label entry—not a higher maximum hit rate.",
              "Next: finding the topic does not yet supply a complete authoring packet.", notes["P3"])
    chart(s, ["Old · topic only", "Old · correct labels", "Topic-first · topic only"], [1, 31, 31], .72, 2.02, 7.23, 3.13, 35)
    text(s, "1/31  →  31/31", 8.24, 2.21, 4.15, .63, 30, True, h.pillar_style("algorithm")["dark"])
    text(s, "With topic-only wording.\nThe fair labeled baseline is also 31/31.", 8.25, 2.99, 4.0, 1.12, 21, True)
    text(s, "30 old gaps: 27 missing subject, 3 missing grade.", 8.25, 4.38, 4.05, .72, 18)
    caption(s, "Same 31 queries, corpus, hybrid ranking, k=5 and relevance targets. A hit = ≥1 expected source among the first five.", 5.30, 13)
    caption(s, "User-supplied matched replay (results.txt); not rerun here. Old a8c338b4 · new 2bdb0ff6 · corpus 8b8fb7b0.", 5.72, 11)

    # P4: native metric chart + packet diagram, with cost/denominator near result.
    s = slide(prs, "Topic Packs provide a fuller writing packet",
              "Compare flat snippets with a structured packet for the question’s topic and task.",
              "abstraction", 4,
              "Measure usable source coverage—and report longer context and false admissions.",
              "Next: even complete evidence can still lead to near-identical questions.", notes["P4"])
    text(s, "Curriculum precision (%)", .71, 2.02, 5.45, .39, 20, True)
    chart(s, ["Flat hybrid", "Structured Topic Pack"], [45.7, 90.32], .70, 2.48, 5.45, 2.16, 100)
    text(s, "Mean of per-case curriculum-ID match fractions;\n31 positive cases with expected curriculum IDs.", .80, 4.90, 5.4, .72, 15)
    tag(s, "FOUR EXPECTED REFERENCE COMPONENTS", 6.53, 2.02, 6.09, "abstraction", 12)
    for label, x, y in [("Knowledge",6.53,2.63),("Question patterns",9.66,2.63),
                        ("Examples",6.53,3.43),("Common mistakes",9.66,3.43)]:
        h.rect(s,x,y,2.96,.59,"FCEEDB",None)
        text(s,label,x+.12,y+.14,2.72,.31,17,True,h.pillar_style("abstraction")["dark"])
    text(s, "Expected aspects: 1/4 → 4/4", 6.55, 4.34, 6.0, .40, 21, True)
    text(s, "Trade-off: ~269 → ~8,588 context characters.\nOne of eight gap cases still admitted incorrectly.", 6.55, 4.90, 6.02, .72, 16)
    caption(s, "Reported E-R2: 40 Math cases (32 positive, 8 gaps). Precision is not answer accuracy. Source: ASTRA RAG report §3.", 5.72, 11)

    # P5: dimensions lead to contrasting worked outputs, with prominent proposal.
    s = slide(prs, "Control variation across compatible dimensions",
              "More examples may still invite imitation. Choose the dimension to change.",
              "pattern", 5,
              "Vary an authorized dimension; recompute and recheck every affected answer.",
              "Next: who supplies enough candidate variations without writing each one by hand?", notes["P5"])
    tag(s, "DESIGN RATIONALE — NO DIVERSITY BENCHMARK", .65, 1.96, 6.50, "neutral", 12)
    for x, label, val in [(0.65,"KNOWLEDGE","Probability"),(3.72,"OPERATION","Direct / complement"),
                          (6.79,"REPRESENTATION","Urn / tree / graph"),(9.86,"CONDITION","Replacement / none")]:
        h.rect(s,x,2.48,2.82,.91,"E1F3EC",None)
        text(s,label,x+.12,2.58,2.58,.25,12,True,h.pillar_style("pattern")["dark"])
        text(s,val,x+.12,2.96,2.58,.32,16,True)
    text(s, "Choose compatible combinations; retain the planned objective and shared conditions.", .70, 3.60, 11.9, .34, 18, True)
    card(s,"Base / new numbers","3R/2B, replace: P(RR) = 9/25\n4R/1B, replace: P(RR) = 16/25\nSame multiply-probabilities method.",.65,4.00,4.02,1.70,"neutral",15)
    card(s,"Change the task","3R/2B, replace:\nP(at least one blue) = 16/25\nNow use a complement.",4.86,4.00,3.76,1.70,"pattern",15)
    card(s,"Change a condition","3R/2B, do not replace:\nP(RR) = 3/10\nNow the draws are dependent.",8.80,4.00,3.88,1.70,"abstraction",15)
    caption(s,"Worked examples, not generated outputs. A changed operation/condition may need a different authorized plan objective.",5.73,11)

    # P6: manual effort rationale + concrete candidate + acceptance boundary.
    s = slide(prs, "Use LLMs to propose, then verify variants",
              "Consider LLM-assisted candidates instead of hand-authoring every possible variant.",
              "algorithm", 6,
              "Automate candidate drafting, not the definition of what counts as valid.",
              "Next: Generation + Verification receives planned constraints and selected evidence.", notes["P6"])
    tag(s,"DESIGN PROPOSAL — LABOR SAVINGS NOT MEASURED",.65,1.96,6.90,"neutral",12)
    card(s,"1 · Preserve the guide","Keep scope, conditions, source and rights.\nAllow an inverse question only if the plan permits it.",.65,2.48,3.64,1.66,"abstraction",17)
    h.add_arrow(s,4.37,3.28,4.78,3.28)
    card(s,"2 · LLM candidate","Five balls; unknown red count r.\nTwo draws, with replacement.\nP(two red) = 9/25. Find r.",4.89,2.48,3.87,1.66,"algorithm",17)
    h.add_arrow(s,8.84,3.28,9.25,3.28)
    card(s,"3 · Acceptance checks","r is an integer, 0 ≤ r ≤ 5.\n(r/5)² = 9/25 → r = 3.\nCheck plan + solve independently.",9.36,2.48,3.32,1.66,"pattern",16)
    h.rect(s,.65,4.42,12.03,.98,"F1F5F9",None)
    text(s,"Instead of: hand-author every variant or keep adding full samples.",.82,4.55,11.68,.30,18,True)
    text(s,"Test: validity · correct answers · reasoning variety · near duplicates · revision time",.82,5.00,11.68,.32,16)
    caption(s,"Authored illustration, not an ASTRA run. No matched manual/rule/LLM/hybrid diversity or author-time result is available.",5.72,11)

    problems = h.check_bounds(prs)
    if problems:
        raise ValueError(problems)
    output = HERE / "planning-fragment.pptx"
    h.save(prs, output)
    (HERE / "planning-story.md").write_text(STORY, encoding="utf-8")
    check = __import__("pptx").Presentation(output)
    if len(check.slides) != 6:
        raise ValueError("The planning fragment must contain exactly six slides")
    for idx, s in enumerate(check.slides, 1):
        if not s.notes_slide.notes_text_frame.text.strip():
            raise ValueError(f"Slide {idx} lacks provenance notes")
    print(json.dumps({"output":str(output),"story":str(HERE / 'planning-story.md'),
                      "slides":len(check.slides),"native_charts":sum(sh.has_chart for s in check.slides for sh in s.shapes),
                      "native_tables":sum(sh.has_table for s in check.slides for sh in s.shapes),
                      "notes":6,"template":str(h.TEMPLATE),"bounds_issues":problems},indent=2))


if __name__ == "__main__":
    build()
