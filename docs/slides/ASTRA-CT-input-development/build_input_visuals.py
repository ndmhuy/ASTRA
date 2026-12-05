"""Build the simplified visual-first ASTRA Input Processing fragment.

All visible objects are editable PowerPoint shapes. The script uses the r05
template helpers and writes only the local fragment, never the working deck or
Drive.
"""
from __future__ import annotations

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "ASTRA-CT-opening-r05"))

from template_helpers import (  # noqa: E402
    add_arrow,
    add_shape,
    add_slide,
    add_text,
    new_presentation,
    pillar_style,
    save,
)


OUTPUT = HERE / "input-visual-fragment.pptx"


def card(slide, x, y, w, h, label, title, body, color, fill="FFFFFF", body_size=17):
    add_shape(slide, x, y, w, h, fill, color, radius=True, name=f"{label} card")
    add_text(slide, label, x + .14, y + .16, w - .28, .26, 13.5, True, color, align="center")
    add_text(slide, title, x + .18, y + .55, w - .36, .34, 20, True, color, align="center")
    add_text(slide, body, x + .20, y + 1.02, w - .40, h - 1.16, body_size, color="0F172A", align="center", valign="middle")


def note(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def slide_1(prs):
    slide = add_slide(
        prs,
        "Input Processing: what must be read before planning?",
        "We zoom into Process input: understand the request, separate each file's job, and keep gaps visible.",
        pillar="decomposition",
        level="L2",
        slide_number=1,
        takeaway="Input processing turns mixed material into evidence that planning can understand.",
        transition="First, compare it with the shortcut that looks easiest.",
    )
    boxes = [
        ("USER INPUT", "request + files", .72, "F1F5F9", "64748B"),
        ("PROCESS INPUT", "meaning + evidence", 3.82, "E6EDFC", "1D4ED8"),
        ("CREATE EXAM", "plan + write + check", 6.92, "F1F5F9", "64748B"),
        ("RETURN", "reviewable package", 10.02, "F1F5F9", "64748B"),
    ]
    for i, (label, body, x, fill, color) in enumerate(boxes):
        card(slide, x, 2.56, 2.48, 1.48, label, body, "", color, fill, body_size=16)
        if i < 3:
            add_arrow(slide, x + 2.58, 3.30, boxes[i + 1][2] - .12, 3.30, color="94A3B8", width=1.8)
    add_text(slide, "The input question", .92, 4.58, 2.24, .28, 16, True, "1E3A8A", align="center")
    add_text(slide, "Can ASTRA preserve requirements and useful source content\nwithout pretending every page was read equally well?", 3.46, 4.50, 8.76, .68, 23, True, "0F172A", align="center", valign="middle")
    note(slide, "INPUT VISUALS 1. Section locator. This slide replaces the dense W3 opening only when the shared workflow locator is not already shown; otherwise use it as the first local input slide. The handoff is conceptual: requirements, source content, read coverage and findings. It is not a captured ASTRA response.")


def slide_2(prs):
    slide = add_slide(
        prs,
        "The shortcut we reject: one LLM reads every raw file",
        "One call must recover layouts, interpret content and decide which material is binding, illustrative or supportive.",
        pillar="problem",
        level="L2",
        slide_number=2,
        takeaway="We do not choose one mixed raw-file call as the final input strategy.",
        transition="What recurring distinction does that shortcut miss?",
    )
    card(slide, .72, 2.45, 2.55, 2.05, "MATRIX", "requirements", "counts\ntopics\ndifficulty\nscoring", "BE123C", "FCE5EA", body_size=16)
    card(slide, 3.56, 2.45, 2.55, 2.05, "SAMPLE", "form", "wording\nquestion type\ngroup layout", "BE123C", "FCE5EA", body_size=16)
    card(slide, 6.40, 2.45, 2.55, 2.05, "REFERENCE", "knowledge", "subject facts\npassages\nfigures", "BE123C", "FCE5EA", body_size=16)
    for x in (3.30, 6.14, 8.98):
        add_arrow(slide, x, 3.48, 9.43, 3.48, color="BE123C", width=1.8)
    add_shape(slide, 9.48, 2.78, 2.92, 1.42, "FCE5EA", "BE123C", radius=True)
    add_text(slide, "ONE LLM CALL", 9.78, 3.06, 2.32, .28, 21, True, "881337", align="center")
    add_text(slide, "roles blur\nstructure flattens", 9.78, 3.48, 2.32, .48, 17, True, "9F1239", align="center", valign="middle")
    add_shape(slide, 1.10, 4.92, 11.04, .74, "FFF7ED", "FDBA74", radius=True)
    add_text(slide, "Large or irrelevant pages add effort; examples can look like rules; tables, groups and figures can lose their relationships.", 1.38, 5.16, 10.48, .24, 15.5, True, "9A3412", align="center")
    note(slide, "INPUT VISUALS 2. This is design rationale, not a controlled comparative result. The matrix constrains the exam; the sample illustrates form; the reference supplies knowledge. A single mixed call can spend context on irrelevant or incorrect material and make structure difficult to inspect. No measured ASTRA superiority claim is made.")


def slide_3(prs):
    slide = add_slide(
        prs,
        "Two recurring observations about input",
        "The shortcut fails because file job and reading condition are different properties.",
        pillar="pattern",
        level="L2",
        slide_number=3,
        takeaway="Role and reading condition are two separate observations about the same input.",
        transition="Next: place the two observations side by side.",
    )
    p = pillar_style("pattern")
    add_shape(slide, .82, 2.42, 11.68, 1.25, p["tint"], p["mid"], radius=True)
    add_text(slide, "Users often use matrices to set exam requirements, sample papers to show question form, and references to supply subject knowledge.", 1.14, 2.74, 11.04, .52, 23, True, p["dark"], align="center", valign="middle")
    add_shape(slide, .82, 4.08, 11.68, 1.25, "F0FDFA", p["mid"], radius=True)
    add_text(slide, "Inputs often arrive as readable text or tables, or as scans and complex layouts that require more interpretation.", 1.14, 4.40, 11.04, .52, 23, True, p["dark"], align="center", valign="middle")
    add_text(slide, "Example: a PDF may be a matrix, a sample, or a reference; a text PDF is not the same reading condition as a scanned PDF.", 1.10, 5.56, 11.10, .28, 14.5, color="475569", align="center")
    note(slide, "INPUT VISUALS 3. Pattern Recognition only. The first statement uses subject + frequency + verb + object and records the recurring document jobs. The second records the recurring reading conditions. There is no routing rule, architecture decision or proposed solution on this slide. File extension alone is insufficient; the examples are observations, not instructions.")


def slide_4(prs):
    slide = add_slide(
        prs,
        "From the observations to a three-step reading route",
        "Because role and reading condition vary independently, the solution separates identification, recovery and handoff.",
        pillar="algorithm",
        level="L2",
        slide_number=4,
        takeaway="Use the lightest suitable reader, then carry source identity and gaps into planning.",
        transition="Follow the route with one Chemistry example.",
    )
    steps = [
        ("1", "IDENTIFY", "Use the user's designation\nand a light content check.", "ECE6FA", "4C1D95"),
        ("2", "READ", "Use text/table extraction for\nreadable structure; use OCR or\nbounded visual reading when needed.", "E1F3EC", "064E3B"),
        ("3", "HAND OFF", "Return role, source, coverage\nand findings. Unknown stays\nunknown; estimates are labelled.", "FFF7ED", "9A3412"),
    ]
    for i, (num, title, body, fill, color) in enumerate(steps):
        x = .84 + i * 4.12
        add_shape(slide, x, 2.42, 3.48, 2.62, fill, color, radius=True)
        add_shape(slide, x + .22, 2.66, .54, .54, color, None, radius=True)
        add_text(slide, num, x + .22, 2.80, .54, .20, 15, True, "FFFFFF", align="center")
        add_text(slide, title, x + .96, 2.76, 2.18, .24, 16, True, color)
        add_text(slide, body, x + .30, 3.48, 2.88, .92, 17, True, "0F172A", align="center", valign="middle")
        if i < 2:
            add_arrow(slide, x + 3.56, 3.72, x + 3.98, 3.72, color="94A3B8", width=1.8)
    add_text(slide, "Planning may form a candidate from usable user scope; final structural readiness is checked separately.", .94, 5.48, 11.44, .30, 15, True, "475569", align="center")
    note(slide, "INPUT VISUALS 4. Algorithm/design begins here, after the observation-only pattern slide. Three core steps: identify a provisional role from user designation plus light inspection; choose a reader according to recoverability; hand off role-aware content, source identity, read coverage and findings. Intake gaps may be flags while planning forms a candidate. An unknown source value is not a planner estimate. The recorded ASTRA wrapper's missing topic/requirement-cell check remains separate; no universal new user gate is introduced.")


def slide_5(prs):
    slide = add_slide(
        prs,
        "Why the route carries gaps forward",
        "Inherited subsystem development exposed three different failures; each one changed what the handoff must retain.",
        pillar="neutral",
        level="L2",
        slide_number=5,
        takeaway="Preserve addresses, coverage and findings; a candidate is not proof of complete reading.",
        transition="Now test the route on one mixed Chemistry request.",
    )
    events = [
        ("LOST ROWS", "keep addresses", "1E3A8A"),
        ("PARTIAL READS", "keep coverage", "0B7A5E"),
        ("SCOPE UNKNOWN", "keep findings", "B45309"),
    ]
    for i, (bad, fix, color) in enumerate(events):
        x = 1.10 + i * 4.05
        add_shape(slide, x, 2.62, 3.05, 1.55, "FFFFFF", color, radius=True)
        add_text(slide, bad, x + .20, 2.96, 2.65, .30, 19, True, color, align="center")
        add_text(slide, "→ " + fix, x + .22, 3.54, 2.61, .28, 18, True, "0F172A", align="center")
        if i < 2:
            add_arrow(slide, x + 3.16, 3.40, x + 3.92, 3.40, color="94A3B8", width=1.5)
    add_text(slide, "Development record of the input/planning core adopted by ASTRA", 1.12, 4.78, 11.08, .24, 14, True, "475569", align="center")
    add_text(slide, "Details stay in the notes: matrix replay, partial image reads, local indexing without semantic scope, and flags continuing into candidate planning.", 1.30, 5.20, 10.72, .42, 15, color="475569", align="center", valign="middle")
    note(slide, "INPUT VISUALS 5. History is intentionally reduced to one causal line. Full anchors: dd331c58d / SH12-MATRIX-FIDELITY-20261114.md (earlier eight application items; later forty addressed units and outcomes); checkpoint 32447b02f with implementation 3bd166655 (ten image replies, four partial, scope timeout); 3907f8fce and 29b0ff498 (199-page local index, unresolved semantic scope, later smaller-input decision); f1e86571c (intake gaps as flags while planning may continue from user scope). At 4cd3a7dc59 / 7c01e06, the outer missing topic/requirement-cell status is separate. These are module-development observations, not a routing benchmark or live quality score.")


def slide_6(prs):
    slide = add_slide(
        prs,
        "Worked Chemistry example: unknown source value, labelled plan estimate",
        "One request shows the handoff without collapsing matrix constraints, sample form and reference knowledge.",
        pillar="neutral",
        level="L2",
        slide_number=6,
        takeaway="A useful candidate can carry an unresolved value without pretending it was recovered.",
        transition="Evaluate fidelity before comparing cost or speed.",
    )
    add_text(slide, "“Create a medium-difficulty Chemistry exam on organic chemistry. Follow the matrix and use the sample for style.”", .88, 2.06, 11.56, .54, 18, True, "0F172A", align="center", valign="middle")
    card(slide, .82, 2.92, 2.62, 1.68, "MATRIX", "requirements", "12 rows\nQ08 level unread", "1D4ED8", "E6EDFC", body_size=16)
    card(slide, 3.80, 2.92, 2.62, 1.68, "SAMPLE", "form", "question type\ngroup layout", "0B7A5E", "E1F3EC", body_size=16)
    card(slide, 6.78, 2.92, 2.62, 1.68, "REFERENCE", "knowledge", "selected\nChemistry pages", "B45309", "FFF7ED", body_size=16)
    add_arrow(slide, 9.62, 3.76, 10.06, 3.76, color="94A3B8", width=1.8)
    add_shape(slide, 10.12, 2.92, 2.28, 1.68, "F8FAFC", "64748B", radius=True)
    add_text(slide, "CANDIDATE", 10.42, 3.20, 1.68, .25, 17, True, "1E293B", align="center")
    add_text(slide, "12 rows\nQ08: unknown", 10.40, 3.66, 1.72, .52, 18, True, "334155", align="center", valign="middle")
    add_shape(slide, .98, 5.02, 11.38, .74, "FFF7ED", "FDBA74", radius=True)
    add_text(slide, "If planning writes “medium” from the overall request, label it as a provisional estimate — not as the matrix value.", 1.22, 5.27, 10.90, .24, 15, True, "9A3412", align="center")
    note(slide, "INPUT VISUALS 6. Constructed example, not captured ASTRA output. The matrix supplies requirements; the sample supplies form; the reference supplies selected knowledge. Q08 difficulty is unread from the matrix. A planner may offer a medium estimate from the user's overall request, but that estimate is not recovered source content. If the exact matrix value is binding, compliance remains unresolved. No universal user confirmation gate is implied.")


def slide_7(prs):
    slide = add_slide(
        prs,
        "Evaluate meaning before efficiency",
        "This is a proposed matched-input evaluation, not a measured claim about routing superiority.",
        pillar="algorithm",
        level="L2",
        slide_number=7,
        takeaway="A route earns an efficiency comparison only after it preserves roles, content and visible gaps.",
        transition="Next: planning assigns usable evidence to exam slots.",
    )
    checks = [
        ("1", "ROLE", "Matrix stays a requirement;\nsample stays an example.", "E1F3EC", "0B7A5E"),
        ("2", "READING", "Rows, groups, formulas\nand figures stay traceable.", "E6EDFC", "1D4ED8"),
        ("3", "HONEST GAP", "Unknown stays unknown;\nestimates carry their basis.", "FFF7ED", "B45309"),
    ]
    for i, (num, title, body, fill, color) in enumerate(checks):
        x = .92 + i * 4.08
        add_shape(slide, x, 2.52, 3.48, 2.15, fill, color, radius=True)
        add_shape(slide, x + .22, 2.70, .42, .42, color, None, radius=True)
        add_text(slide, num, x + .22, 2.80, .42, .18, 14, True, "FFFFFF", align="center")
        add_text(slide, title, x + .84, 2.78, 2.18, .24, 16, True, color)
        add_text(slide, body, x + .32, 3.52, 2.84, .62, 17, True, "0F172A", align="center", valign="middle")
    add_shape(slide, 1.32, 5.04, 10.72, .68, "F8FAFC", "CBD5E1", radius=True)
    add_text(slide, "Only then compare calls, tokens, elapsed time and cost on the same held-out files.", 1.56, 5.26, 10.24, .24, 16, True, "334155", align="center")
    note(slide, "INPUT VISUALS 7. Proposed evaluation only. Use held-out public or synthetic matched files: matrices, samples, references, native text, scans, formulas, figures, partial reads and conflicts. Measure role fidelity, relationship/field recovery, coverage, provenance of estimates, candidate status and required-field checks. Compare calls, tokens, time and cost only after information fidelity. Keep failed and partial attempts in the denominator. No measured superiority result is claimed.")


def build(output=OUTPUT):
    prs = new_presentation()
    prs.core_properties.title = "ASTRA · Input Processing · Simplified Visual Fragment"
    prs.core_properties.subject = "Role-aware, condition-aware input processing"
    prs.core_properties.author = "ASTRA Computational Thinking revision"
    for builder in (slide_1, slide_2, slide_3, slide_4, slide_5, slide_6, slide_7):
        builder(prs)
    save(prs, output)
    print(f"saved {output} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build()
