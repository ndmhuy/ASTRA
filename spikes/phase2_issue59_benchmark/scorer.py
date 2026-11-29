"""Strict, offline synthetic ledger contract and paired scorer; Python >=3.10."""

import argparse
import hashlib
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
DIMENSIONS = ("validity", "key", "solution", "objective", "format")
LABELS = {"pass", "fail", "unassessed"}
STATUSES = {"complete", "fail", "defer", "timeout", "unsupported"}
METRICS = (
    "teacher_minutes",
    "cost_usd",
    "input_tokens",
    "output_tokens",
    "attempts",
    "latency_seconds",
)
RATES = (
    "strict_yield",
    "answer_unit_yield",
    "completeness",
    "assessment_coverage",
    "answer_unit_assessment_coverage",
    "answer_unit_key_coverage",
    "false_verification_rate",
)


class Invalid(ValueError):
    """Input violates the registered synthetic contract."""


def require(condition, message):
    if not condition:
        raise Invalid(message)


def fields(value, names, context):
    require(type(value) is dict and set(value) == set(names), f"{context}: wrong fields")


def identifier(value):
    require(
        type(value) is str and re.fullmatch(r"[A-Za-z0-9_.-]+", value),
        "invalid identifier",
    )


def integer(value, minimum=0):
    require(type(value) is int and minimum <= value <= 10**12, "invalid integer")


def digest(value, length):
    require(
        type(value) is str and re.fullmatch(rf"[0-9a-f]{{{length}}}", value),
        "invalid SHA digest",
    )


def unique_ids(values):
    require(type(values) is list and bool(values), "expected nonempty ID list")
    for value in values:
        identifier(value)
    require(len(set(values)) == len(values), "duplicate IDs")


def _object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _constant(value):
    raise Invalid(f"nonfinite JSON constant: {value}")


def parse_json(text):
    try:
        return json.loads(text, object_pairs_hook=_object, parse_constant=_constant)
    except (ValueError, RecursionError) as exc:
        raise Invalid(f"invalid JSON: {exc}") from exc


def planned_ids(case):
    return {
        "items": [item["item_id"] for item in case["items"]],
        "answer_units": [unit for item in case["items"] for unit in item["unit_ids"]],
    }


def source_family_components(cases):
    """Transitive same-source OR same-family components, scoped within cohorts."""
    parents = {case_id: case_id for case_id in cases}

    def root(case_id):
        while parents[case_id] != case_id:
            parents[case_id] = parents[parents[case_id]]
            case_id = parents[case_id]
        return case_id

    seen = {}
    for case_id, case in cases.items():
        for dimension in ("source_id", "family_id"):
            key = (case["cohort"], dimension, case[dimension])
            if key in seen:
                parents[root(case_id)] = root(seen[key])
            else:
                seen[key] = case_id
    components = defaultdict(list)
    for case_id in sorted(cases):
        components[root(case_id)].append(case_id)
    return sorted(components.values())


def load_protocol(path):
    path = Path(path)
    raw = path.read_bytes()
    protocol = parse_json(raw.decode("utf-8"))
    fields(
        protocol,
        (
            "schema_version",
            "stage",
            "synthetic_only",
            "owner_approval",
            "arms",
            "repeats",
            "effective_modes",
            "rubric_sha256",
            "scorer_sha256",
            "analysis",
            "cases",
        ),
        "protocol",
    )
    require(
        type(protocol["schema_version"]) is int and protocol["schema_version"] == 1,
        "unsupported schema",
    )
    require(
        protocol["stage"] == "pre-G1-preparation" and protocol["synthetic_only"] is True,
        "only synthetic pre-G1 preparation is supported",
    )
    require(protocol["owner_approval"] is None, "this draft cannot encode owner approval")
    require(protocol["arms"] == ["A", "B"], "expected symbolic A/B arms")
    require(
        protocol["effective_modes"] == {"A": "synthetic_stub", "B": "synthetic_stub"},
        "only synthetic stubs are supported",
    )
    integer(protocol["repeats"], 1)
    require(protocol["repeats"] <= 1000, "excessive synthetic repeat count")
    digest(protocol["scorer_sha256"], 64)
    require(
        hashlib.sha256(Path(__file__).read_bytes()).hexdigest() == protocol["scorer_sha256"],
        "scorer hash mismatch",
    )
    digest(protocol["rubric_sha256"], 64)
    require(
        hashlib.sha256(path.with_name("rubric.md").read_bytes()).hexdigest()
        == protocol["rubric_sha256"],
        "rubric hash mismatch",
    )
    analysis = protocol["analysis"]
    fields(
        analysis,
        ("bootstrap_seed", "bootstrap_resamples", "confidence", "weighting", "cluster_policy"),
        "analysis",
    )
    require(analysis["weighting"] == "equal_case_after_equal_repeat", "unsupported weighting")
    require(
        analysis["cluster_policy"] == "source_or_family_components_within_matrix",
        "unsupported cluster policy",
    )
    integer(analysis["bootstrap_seed"])
    integer(analysis["bootstrap_resamples"], 100)
    require(analysis["bootstrap_resamples"] <= 100_000, "excessive bootstrap resamples")
    require(
        type(analysis["confidence"]) is float and analysis["confidence"] == 0.95,
        "expected 95% percentile intervals",
    )
    require(type(protocol["cases"]) is list and bool(protocol["cases"]), "missing cases")
    cases, matrix_cohorts = {}, {}
    for case in protocol["cases"]:
        fields(
            case,
            ("case_id", "cohort", "family_id", "source_id", "matrix_id", "split", "items"),
            "case",
        )
        for key in ("case_id", "cohort", "family_id", "source_id", "matrix_id"):
            identifier(case[key])
        require(case["split"] == "development", "no holdout or other splits in this spike")
        require(case["case_id"] not in cases, "duplicate case")
        require(type(case["items"]) is list and bool(case["items"]), "missing planned items")
        for item in case["items"]:
            fields(item, ("item_id", "unit_ids"), "planned item")
            identifier(item["item_id"])
            unique_ids(item["unit_ids"])
        for ids in planned_ids(case).values():
            unique_ids(ids)
        if case["cohort"] == "thpt_34":
            require(
                [len(item["unit_ids"]) for item in case["items"]] == [1] * 12 + [4] * 4 + [1] * 6,
                "THPT requires 22 items / 34 units",
            )
        require(
            case["matrix_id"] not in matrix_cohorts
            or matrix_cohorts[case["matrix_id"]] == case["cohort"],
            "matrix cluster crosses cohort",
        )
        matrix_cohorts[case["matrix_id"]] = case["cohort"]
        cases[case["case_id"]] = case
    for component in source_family_components(cases):
        require(
            len({cases[case_id]["matrix_id"] for case_id in component}) == 1,
            f"source/family component crosses matrix clusters: {', '.join(component)}",
        )
    return protocol, hashlib.sha256(raw).hexdigest()


def blank_assessment(item):
    return {
        "item_id": item["item_id"],
        "present": False,
        **dict.fromkeys(DIMENSIONS, "unassessed"),
        "unit_keys": dict.fromkeys(item["unit_ids"], "unassessed"),
        "verifier_accepted": None,
    }


def key_rollup(labels):
    if "fail" in labels:
        return "fail"
    return "pass" if all(label == "pass" for label in labels) else "unassessed"


def quality(labels):
    if "fail" in labels:
        return False
    return True if all(label == "pass" for label in labels) else None


def validate_row(row, protocol, protocol_hash, cases):
    fields(
        row,
        (
            "schema_version",
            "case_id",
            "repeat",
            "arm",
            "protocol_sha256",
            "build_sha",
            "effective_mode",
            "status",
            "planned_ids",
            "item_assessments",
            "metrics",
        ),
        "row",
    )
    require(
        type(row["schema_version"]) is int and row["schema_version"] == 1, "unsupported row schema"
    )
    identifier(row["case_id"])
    require(row["case_id"] in cases, "unregistered case")
    case = cases[row["case_id"]]
    integer(row["repeat"], 1)
    require(row["repeat"] <= protocol["repeats"], "unregistered repeat")
    require(type(row["arm"]) is str and row["arm"] in protocol["arms"], "unregistered arm")
    require(row["protocol_sha256"] == protocol_hash, "protocol hash mismatch")
    digest(row["build_sha"], 40)
    require(row["effective_mode"] == protocol["effective_modes"][row["arm"]], "mode mismatch")
    require(type(row["status"]) is str and row["status"] in STATUSES, "invalid status")
    require(row["planned_ids"] == planned_ids(case), "planned ID mismatch")
    fields(row["metrics"], METRICS, "metrics")
    for name, value in row["metrics"].items():
        if value is None:
            continue
        if name in {"attempts", "input_tokens", "output_tokens"}:
            integer(value)
        else:
            require(
                type(value) in (int, float) and 0 <= value <= 10**12 and math.isfinite(value),
                f"invalid metric: {name}",
            )
    require(type(row["item_assessments"]) is list, "assessments must be a list")
    planned = {item["item_id"]: item for item in case["items"]}
    assessments = {}
    for assessment in row["item_assessments"]:
        fields(
            assessment,
            ("item_id", "present", *DIMENSIONS, "unit_keys", "verifier_accepted"),
            "assessment",
        )
        identifier(assessment["item_id"])
        item_id = assessment["item_id"]
        require(item_id in planned and item_id not in assessments, "extra/duplicate assessment")
        require(type(assessment["present"]) is bool, "presence must be boolean")
        require(
            all(type(assessment[d]) is str and assessment[d] in LABELS for d in DIMENSIONS),
            "invalid rubric label",
        )
        fields(assessment["unit_keys"], planned[item_id]["unit_ids"], "unit keys")
        require(
            all(type(v) is str and v in LABELS for v in assessment["unit_keys"].values()),
            "invalid unit key label",
        )
        require(
            assessment["key"] == key_rollup(list(assessment["unit_keys"].values())),
            "item key disagrees with unit keys",
        )
        accepted = assessment["verifier_accepted"]
        require(accepted is None or type(accepted) is bool, "invalid acceptance verdict")
        if not assessment["present"]:
            require(
                assessment == blank_assessment(planned[item_id]),
                "absent items must be unassessed with null acceptance",
            )
        assessments[item_id] = assessment
    return {
        **row,
        "item_assessments": [
            assessments.get(item["item_id"], blank_assessment(item)) for item in case["items"]
        ],
    }


def load_ledger(path, protocol, protocol_hash):
    cases = {case["case_id"]: case for case in protocol["cases"]}
    rows, builds = {}, {}
    with Path(path).open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            try:
                require(bool(line.strip()), "blank ledger line")
                row = validate_row(parse_json(line), protocol, protocol_hash, cases)
                key = (row["case_id"], row["repeat"], row["arm"])
                require(key not in rows, "duplicate case/repeat/arm")
                require(
                    row["arm"] not in builds or builds[row["arm"]] == row["build_sha"],
                    "build changed within arm",
                )
                rows[key] = row
                builds[row["arm"]] = row["build_sha"]
            except Invalid as exc:
                raise Invalid(f"line {line_number}: {exc}") from exc
    expected = {
        (case, repeat, arm)
        for case in cases
        for repeat in range(1, protocol["repeats"] + 1)
        for arm in protocol["arms"]
    }
    require(set(rows) == expected, f"missing scheduled rows: {len(expected - set(rows))}")
    return [rows[key] for key in sorted(rows)]


def ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def complete_mean(values):
    return mean(values) if values and all(value is not None for value in values) else None


def summarize(rows):
    counts = Counter()
    for row in rows:
        for item in row["item_assessments"]:
            strict = quality([item[d] for d in DIMENSIONS])
            non_key = [item[d] for d in DIMENSIONS if d != "key"]
            units = {unit: quality([*non_key, key]) for unit, key in item["unit_keys"].items()}
            assessed_units = sum(
                "unassessed" not in [*non_key, key] for key in item["unit_keys"].values()
            )
            counts.update(
                {
                    "planned_items": 1,
                    "planned_units": len(units),
                    "present_items": item["present"],
                    "assessed_items": assessed_units == len(units),
                    "assessed_units": assessed_units,
                    "assessed_unit_keys": sum(
                        key != "unassessed" for key in item["unit_keys"].values()
                    ),
                    "usable_items": strict is True,
                    "usable_units": sum(v is True for v in units.values()),
                    "accepted_items": item["verifier_accepted"] is True,
                    "false_verified": item["verifier_accepted"] is True and strict is False,
                    "acceptance_unassessed": item["verifier_accepted"] is True and strict is None,
                    "acceptance_unknown": item["present"] and item["verifier_accepted"] is None,
                }
            )
    rates = {
        "strict_yield": ratio(counts["usable_items"], counts["planned_items"]),
        "answer_unit_yield": ratio(counts["usable_units"], counts["planned_units"]),
        "completeness": ratio(counts["present_items"], counts["planned_items"]),
        "assessment_coverage": ratio(counts["assessed_items"], counts["planned_items"]),
        "answer_unit_assessment_coverage": ratio(counts["assessed_units"], counts["planned_units"]),
        "answer_unit_key_coverage": ratio(counts["assessed_unit_keys"], counts["planned_units"]),
        "false_verification_rate": None
        if counts["acceptance_unassessed"] or counts["acceptance_unknown"]
        else ratio(counts["false_verified"], counts["accepted_items"]),
    }
    counts["acceptance_recorded"] = sum(
        item["verifier_accepted"] is not None for row in rows for item in row["item_assessments"]
    )
    return {
        "n_runs": len(rows),
        "counts": {name: int(value) for name, value in counts.items()},
        "status_counts": {
            status: sum(row["status"] == status for row in rows) for status in sorted(STATUSES)
        },
        **rates,
        "metrics": {
            name: {
                "mean": complete_mean([row["metrics"][name] for row in rows]),
                "total": None
                if any(row["metrics"][name] is None for row in rows)
                else sum(row["metrics"][name] for row in rows),
                "n_known": sum(row["metrics"][name] is not None for row in rows),
                "n_total": len(rows),
            }
            for name in METRICS
        },
    }


def clustered(values, cases, analysis):
    """Resample validated manifest blocks; retain nested case/repeat weights."""
    groups = defaultdict(list)
    for case_id, value in values.items():
        groups[cases[case_id]["matrix_id"]].append(value)
    result = {
        "n_cases": len(values),
        "n_known_cases": sum(v is not None for v in values.values()),
        "n_matrix_clusters": len(groups),
        "mean_delta": complete_mean(list(values.values())),
        "ci95": None,
    }
    if result["mean_delta"] is None or len(groups) < 2:
        return result
    rng = random.Random(analysis["bootstrap_seed"])
    clusters = [groups[key] for key in sorted(groups)]
    samples = sorted(
        mean([value for group in rng.choices(clusters, k=len(clusters)) for value in group])
        for _ in range(analysis["bootstrap_resamples"])
    )
    alpha = (1 - analysis["confidence"]) / 2
    result["ci95"] = [
        samples[math.floor(alpha * (len(samples) - 1))],
        samples[math.ceil((1 - alpha) * (len(samples) - 1))],
    ]
    return result


def score(protocol_path, ledger_path):
    protocol, protocol_hash = load_protocol(protocol_path)
    rows = load_ledger(ledger_path, protocol, protocol_hash)
    cases = {case["case_id"]: case for case in protocol["cases"]}
    runs = []
    for row in rows:
        scores = summarize([row])
        items = []
        for item in row["item_assessments"]:
            non_key = [item[d] for d in DIMENSIONS if d != "key"]
            items.append(
                {
                    **item,
                    "strict_score": quality([item[d] for d in DIMENSIONS]),
                    "unit_scores": {
                        unit: quality([*non_key, key]) for unit, key in item["unit_keys"].items()
                    },
                }
            )
        runs.append({**row, "item_assessments": items, "scores": scores})
    cohorts = {}
    for cohort in sorted({case["cohort"] for case in cases.values()}):
        subset = [row for row in runs if cases[row["case_id"]]["cohort"] == cohort]
        indexed = {(row["case_id"], row["repeat"], row["arm"]): row for row in subset}
        pairs = []
        case_ids = sorted({row["case_id"] for row in subset})
        for case_id in case_ids:
            for repeat in range(1, protocol["repeats"] + 1):
                a, b = [indexed[case_id, repeat, arm] for arm in protocol["arms"]]
                av = {**{name: a["scores"][name] for name in RATES}, **a["metrics"]}
                bv = {**{name: b["scores"][name] for name in RATES}, **b["metrics"]}
                pairs.append(
                    {
                        "case_id": case_id,
                        "repeat": repeat,
                        "delta": {
                            name: None
                            if av[name] is None or bv[name] is None
                            else bv[name] - av[name]
                            for name in (*RATES, *METRICS)
                        },
                    }
                )
        paired = {}
        for name in (*RATES, *METRICS):
            values = {
                case_id: complete_mean(
                    [pair["delta"][name] for pair in pairs if pair["case_id"] == case_id]
                )
                for case_id in case_ids
            }
            paired[name] = {
                "weighting": protocol["analysis"]["weighting"],
                "contrast": "B_minus_A",
                "n_pairs": len(pairs),
                "n_known_pairs": sum(pair["delta"][name] is not None for pair in pairs),
                **clustered(values, cases, protocol["analysis"]),
            }
        arms = {}
        for arm in protocol["arms"]:
            pooled = summarize([row for row in subset if row["arm"] == arm])
            arms[arm] = {
                **pooled,
                "rate_weighting": protocol["analysis"]["weighting"],
                "pooled_rates": {
                    "weighting": "pooled_numerators_and_denominators",
                    **{name: pooled[name] for name in RATES},
                },
            }
            for name in RATES:
                case_rates = [
                    complete_mean(
                        [
                            indexed[case_id, repeat, arm]["scores"][name]
                            for repeat in range(1, protocol["repeats"] + 1)
                        ]
                    )
                    for case_id in case_ids
                ]
                arms[arm][name] = complete_mean(case_rates)
        matrix_clusters = defaultdict(list)
        for case_id in case_ids:
            matrix_clusters[cases[case_id]["matrix_id"]].append(case_id)
        cohorts[cohort] = {
            "cluster_policy": protocol["analysis"]["cluster_policy"],
            "dependency_components": source_family_components(
                {key: cases[key] for key in case_ids}
            ),
            "matrix_clusters": {key: matrix_clusters[key] for key in sorted(matrix_clusters)},
            "arms": arms,
            "pairs": pairs,
            "paired": paired,
        }
    return {
        "schema_version": 2,
        "synthetic_only": True,
        "protocol_sha256": protocol_hash,
        "rubric_sha256": protocol["rubric_sha256"],
        "scorer_sha256": protocol["scorer_sha256"],
        "runs": runs,
        "cohorts": cohorts,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--protocol", type=Path, default=HERE / "protocol.json")
    parser.add_argument("--output", type=Path, help="new UTF-8 report file; never overwrite")
    args = parser.parse_args(argv)
    try:
        result = score(args.protocol, args.ledger)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
        if args.output:
            with args.output.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(rendered + "\n")
    except (Invalid, OSError, UnicodeError) as exc:
        print(f"Invalid benchmark input: {exc}", file=sys.stderr)
        return 2
    if not args.output:
        print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
