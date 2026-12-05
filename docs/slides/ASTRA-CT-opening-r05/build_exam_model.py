"""Build the ASTRA r05 Exam Modeling author fragment.

Run with /private/tmp/astra-ct-pptx-venv/bin/python from this directory.
The output uses the supplied native ASTRA CT template and remains editable.
"""
from __future__ import annotations

from pathlib import Path

from template_helpers import (
    add_arrow,
    add_panel,
    add_shape,
    add_slide,
    add_table,
    add_text,
    new_presentation,
    pillar_style,
    save,
)


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "exam-model-fragment.pptx"


def _box(slide, x, y, w, h, fill, line=None):
    return add_shape(slide, x, y, w, h, fill=fill, line=line)


def _text(slide, value, x, y, w, h, size=14, bold=False, color="0F172A", **kwargs):
    return add_text(slide, value, x, y, w, h, size=size, bold=bold, color=color, **kwargs)


def slide_m1(prs):
    slide = add_slide(
        prs,
        "One exam is a structured object, not a bag of questions",
        "Exam Modeling begins with the relationships that make a paper an exam",
        pillar="decomposition",
        level="L2",
        slide_number=1,
        takeaway="Model the relationships that make a paper an exam, not only the list of stems.",
        transition="Next: scope profiles decide which formats and rules this structure may contain.",
        notes=(
            "EXAM MODELING M1. Conceptual design proposal, not a verified ASTRA class hierarchy. "
            "Composite is a public design analogy from the cited MSDN article. The constructed "
            "chemistry passage is illustrative, not an official sample or application output. "
            "Source requirements: WRITING-CONTRACT.md §15; user conceptual schema; "
            "exam-modeling-public-evidence.md. No benchmark result is claimed."
        ),
    )
    d = pillar_style("decomposition")
    # Left: concrete passage and group boundary.
    add_panel(
        slide,
        "CONCRETE SHARED PASSAGE",
        "A laboratory sample contains ethanoic acid.\nThe author asks users to identify the functional group\nand interpret the titration result.",
        .6,
        2.05,
        3.25,
        2.10,
        pillar="decomposition",
        body_size=14,
    )
    _text(slide, "Constructed illustration — not an official sample or live output.", .78, 4.27, 2.90, .42, size=12, color="475569", italic=True)
    # Center: object composition.
    _box(slide, 4.30, 2.05, 4.25, 3.17, d["tint"])
    _text(slide, "PROPOSED COMPOSITE-INSPIRED MODEL", 4.52, 2.22, 3.82, .28, size=12, bold=True, color=d["dark"])
    nodes = [
        (5.40, 2.72, 2.05, .55, "Paper", d["dark"]),
        (4.67, 3.62, 1.72, .55, "Section", d["mid"]),
        (6.56, 3.62, 1.84, .55, "SharedStimulusGroup?", d["mid"]),
        (5.04, 4.55, 1.34, .50, "Question", d["mid"]),
        (6.63, 4.55, 1.34, .50, "Question", d["mid"]),
    ]
    for x, y, w, h, label, fill in nodes:
        _box(slide, x, y, w, h, fill, None)
        _text(slide, label, x+.05, y+.14, w-.10, .22, size=13, bold=True, color="FFFFFF", align="center")
    add_arrow(slide, 6.42, 3.27, 5.53, 3.55, d["mid"], 1.4)
    add_arrow(slide, 6.42, 3.27, 7.42, 3.55, d["mid"], 1.4)
    add_arrow(slide, 5.53, 4.18, 5.70, 4.50, d["mid"], 1.4)
    add_arrow(slide, 7.42, 4.18, 7.30, 4.50, d["mid"], 1.4)
    # Right: why boundary matters.
    add_panel(
        slide,
        "PRESERVE THE LINK",
        "Q1: functional group\nQ2: titration interpretation\n\nBoth questions retain the shared passage, group boundary and their own IDs. A flat list can lose that relationship.",
        8.91,
        2.05,
        3.82,
        3.17,
        pillar="decomposition",
        body_size=14,
    )
    add_arrow(slide, 3.98, 3.08, 4.22, 3.08, d["mid"], 1.8)
    add_arrow(slide, 8.62, 3.62, 8.84, 3.62, d["mid"], 1.8)


def slide_m2(prs):
    slide = add_slide(
        prs,
        "Scope profiles decide what a paper may contain",
        "A shared structure still needs an explicit exam-family rule set",
        pillar="neutral",
        level="L2",
        slide_number=2,
        takeaway="The paper chooses a profile; the profile chooses which question behavior is legal.",
        transition="Next: share one question contract while specializing each format's behavior.",
        notes=(
            "EXAM MODELING M2. Public official format facts, not ASTRA benchmark results. "
            "THPT format facts are from the Ministry Quality Management Department notice cited "
            "in exam-modeling-public-evidence.md. V-ACT 2026 120 MCQ/150 minutes is from the "
            "official VNU-HCM CETQA introduction; four choices/one correct is from the official "
            "sample instructions. ScopeProfile is a proposed conceptual model. Do not imply all "
            "papers use all three THPT formats or that V-ACT does."
        ),
    )
    headers = ["Profile", "Grounded format fact", "Modeling consequence"]
    rows = [
        [
            "THPT 2025 objective formats",
            "Up to three objective formats; language exams use MCQ; true/false has four statements; short-answer is a final response.",
            "Allow format-specific rules. Do not force all three formats into every paper.",
        ],
        [
            "V-ACT 2026",
            "120 questions, 150 minutes, paper-based MCQ; sample instructions use four choices and one correct answer.",
            "Profile is 120 MCQ, not a mixture of MCQ, true/false and short-answer.",
        ],
        [
            "Other / user-created profile",
            "No universal format is established by this source set.",
            "Keep allowed formats, timing and answer encoding explicit; do not borrow defaults silently.",
        ],
    ]
    add_table(slide, headers, rows, .6, 2.05, 12.13, 3.55, pillar="neutral", widths=[2.45, 5.05, 4.63], size=13.5, header_size=13)
    _text(slide, "A profile is proposed rule data: allowed formats + sections + timing + scoring + answer encoding.", .72, 5.73, 11.82, .27, size=13.5, bold=True, color="1E293B")


def slide_m3(prs):
    slide = add_slide(
        prs,
        "One question contract, different format strategies",
        "Share identity and provenance; specialize how each format creates and checks an answer",
        pillar="abstraction",
        level="L3",
        slide_number=3,
        takeaway="Share the question's identity and evidence; specialize the behavior that creates and checks its answer.",
        transition="Next: a designed MCQ makes its error targets and checks visible.",
        notes=(
            "EXAM MODELING M3. The contract and strategy names are proposed conceptual types, "
            "not verified ASTRA runtime interfaces. Strategy is a public design analogy from the "
            "cited MSDN article: the caller selects a compatible algorithm. The official format "
            "facts and profile-specific short-answer boundary are in exam-modeling-public-evidence.md. "
            "No implementation or benchmark result is claimed."
        ),
    )
    a = pillar_style("abstraction")
    _box(slide, .6, 2.05, 12.13, 1.18, a["tint"])
    _text(slide, "PROPOSED COMMON CONTRACT", .82, 2.22, 2.55, .24, size=12, bold=True, color=a["dark"])
    _text(slide, "QuestionContract = { id, section, group?, topic, level, score, stem, visual?, source_links, format, answer_shape }", .82, 2.64, 11.58, .34, size=16, bold=True, color=a["dark"])
    _text(slide, "Same purpose-level fields; no single answer encoding is forced.", .82, 3.02, 11.58, .24, size=13.5, color="475569")
    # Three strategy branches.
    labels = [
        ("MCQStrategy", "4 options\nexactly 1 correct", a["dark"]),
        ("TrueFalseStrategy", "4 statements\n4 truth values", a["mid"]),
        ("ShortNumericStrategy", "profile-specific\nnumeric encoding/length", "78350F"),
    ]
    xs = [.6, 4.53, 8.46]
    for x, (name, body, fill) in zip(xs, labels):
        _box(slide, x, 3.83, 3.63, 1.52, fill)
        _text(slide, name, x+.15, 4.05, 3.33, .30, size=17, bold=True, color="FFFFFF", align="center")
        _text(slide, body, x+.15, 4.54, 3.33, .53, size=15, color="FFFFFF", align="center")
        add_arrow(slide, 6.67, 3.25, x+1.82, 3.77, fill, 1.4)
    _text(slide, "The selected profile chooses the compatible strategy.", .72, 5.70, 11.82, .28, size=13.5, bold=True, color="475569", align="center")


def slide_m4(prs):
    slide = add_slide(
        prs,
        "A designed MCQ makes its checks visible",
        "One constructed question shows the contract, plausible error targets and type-specific validation",
        pillar="neutral",
        level="L3",
        slide_number=4,
        takeaway="A type-specific strategy makes intended reasoning, error targets and validation inspectable.",
        transition="The model now gives Input Processing and the later Create Exam zoom a stable contract to populate and verify.",
        notes=(
            "EXAM MODELING M4. Constructed illustration only; not observed student frequency and not "
            "ASTRA output. The derivative answer and distractors follow the suggested example in "
            "exam-modeling-public-evidence.md. Waterloo supports plausible/conceptual distractors as "
            "teaching guidance; it does not provide these frequencies. Official VNU-HCM sample "
            "instructions support four choices and one correct answer. The validation steps are a "
            "proposed check, not an executed ASTRA validation."
        ),
    )
    n = pillar_style("neutral")
    add_panel(
        slide,
        "CONSTRUCTED MCQ — DERIVATIVE",
        "If f(x) = x³, what is f′(2)?\n\nA. 8     B. 6     C. 4     D. 12\n\nCorrect: D. 12, because f′(x) = 3x².",
        .6,
        2.05,
        5.03,
        3.08,
        pillar="neutral",
        body_size=16,
    )
    headers = ["Option", "Designed error target", "Strategy check"]
    rows = [
        ["A — 8", "Evaluate f(2), not f′(2)", "Re-derive and reject mismatch"],
        ["B — 6", "Use 3x instead of 3x²", "Re-derive derivative"],
        ["C — 4", "Omit coefficient 3", "Compare exact numeric result"],
        ["D — 12", "Correct derivative + substitution", "Confirm exactly one match"],
    ]
    add_table(slide, headers, rows, 5.93, 2.05, 6.80, 3.08, pillar="neutral", widths=[1.12, 2.90, 2.78], size=13.2, header_size=12.5)
    _text(slide, "Designed error targets are not measured student frequencies.", .72, 5.70, 11.82, .28, size=13.5, color="475569", align="center", italic=True)


def build():
    prs = new_presentation()
    prs.core_properties.title = "ASTRA — Exam Modeling"
    prs.core_properties.subject = "Opening r05 — editable Exam Modeling zoom"
    prs.core_properties.author = "ASTRA presentation team"
    prs.core_properties.keywords = "ASTRA, exam modeling, scope profiles, question contract"
    slide_m1(prs)
    slide_m2(prs)
    slide_m3(prs)
    slide_m4(prs)
    save(prs, OUTPUT)
    print(f"wrote {OUTPUT} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build()
