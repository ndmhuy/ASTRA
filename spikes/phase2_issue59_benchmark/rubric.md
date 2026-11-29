# Blind rubric v1 — synthetic preparation

For independent raters of synthetic, immutable **pre-edit** artifacts. This is a
draft for owner review, not an approved benchmark or a release gate. The protocol
hash binds these exact UTF-8 bytes through `rubric_sha256`.

Before any teacher edit, an organizer assigns opaque artifact codes, removes arm,
model, tool traces, verifier verdicts and timestamps, randomizes presentation with
a recorded seed, and stores the mapping separately from score sheets. Raters see
the same frozen plan/objective/format specification and synthetic reference facts.
They first solve independently without the proposed key, then inspect the proposed
key and solution. They never see the other arm's artifact while rating an item.
Two independent ratings and an adjudicated sheet are retained; disagreement is
resolved with a reason, without consulting arm identity. The scorer consumes the
adjudicated sheet; it does not simulate raters or infer correctness from a verifier.

Each dimension is `pass`, `fail`, or `unassessed`. Pass requires explicit evidence;
unreadable, missing or insufficient evidence is unassessed. Record reasons in the
private rating worksheet before unblinding. These binary anchors are provisional
until owner approval; do not tune them after inspecting outcomes.

| Dimension | Pass anchor | Fail anchor |
| --- | --- | --- |
| Validity | Solvable, unambiguous, internally consistent stem and assumptions | Contradiction, ambiguity affecting the answer, impossible or underspecified task |
| Key | Independent solution supports each answer unit and required precision | Wrong answer, multiple admissible answers where one is required, wrong truth value |
| Solution | Complete, correct reasoning supports the proposed key at the requested level | Invalid inference, missing essential reasoning, or explanation contradicts the answer |
| Objective | Tests the planned objective and cognitive demand using permitted knowledge | Off-objective, wrong demand or disallowed prerequisite |
| Format | Meets planned type, labels, required fields and render/readability constraints | Wrong type, broken labels, missing required content or unreadable rendering |

Rate key correctness for **each answer unit**. The item's key label is fail if any
unit fails, pass if all pass, otherwise unassessed. A strict item is usable only
when all five dimensions pass; a four-statement item needs all four keys. An
answer unit is usable when its key and the four non-key item dimensions pass.
A known failure establishes non-usability even if another dimension is unassessed.
Otherwise a partly assessed item has a null strict score. An absent item has all
labels unassessed, null strict/unit scores, and no invented zero quality score.
ITT yield still uses every planned item/unit in its denominator: unassessed work
does not contribute demonstrated usable output. Report assessment coverage beside
this lower-bound yield; never describe it as an assessed-only accuracy rate.

Full item assessment requires all four non-key labels and **every** planned unit
key to be assessed. Full answer-unit assessment requires that unit's key and all
four non-key labels to be assessed. A failed key rollup cannot hide unassessed
keys. Report key-label coverage separately as `answer_unit_key_coverage`; a known
failure can settle usability without completing assessment of the whole rubric.

Record the system's **pre-edit** acceptance separately after blind adjudication.
False verification means accepted with at least one known rubric failure. Accepted
artifacts with unresolved usability have unknown false-verification status.
Report known false counts, acceptance coverage and unknown counts; the rate is
null if any accepted artifact is unresolved, if any present artifact lacks an
acceptance verdict, or if there are no acceptances.
Absent artifacts cannot carry an acceptance verdict. Verifier rejection is not a
human correctness label.

Only then start the teacher clock: inspect, correct/rewrite, and approve or abandon
the whole planned output. Include time spent dealing with failed/partial runs;
stop at approval/abandonment and log interruptions and an abandonment reason.
Record elapsed active minutes, including zero only when actually observed as zero.
Retain the original artifact and score sheet separately from edits. Raters must
not revise blind scores to match repaired output. This spike contains synthetic
labels and times solely to exercise arithmetic; no human ratings were collected.
