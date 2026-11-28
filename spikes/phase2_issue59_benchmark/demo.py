"""Write an invented JSONL ledger and score it without providers or human ratings."""

import argparse
import json
from pathlib import Path

from scorer import DIMENSIONS, HERE, METRICS, load_protocol, planned_ids, score


def demo_rows(protocol, protocol_hash):
    rows = []
    for case in protocol["cases"]:
        for repeat in range(1, protocol["repeats"] + 1):
            for arm in protocol["arms"]:
                status = "complete"
                if arm == "B" and case["case_id"] == "synth-thpt-2":
                    status = ("fail", "defer")[repeat - 1]
                if arm == "B" and case["case_id"] == "synth-thpt-3":
                    status = ("timeout", "unsupported")[repeat - 1]
                assessments = []
                for index, item in enumerate(case["items"]):
                    if status != "complete" and not (status == "fail" and index == 0):
                        continue
                    if case["cohort"] == "short" and arm == "B" and repeat == 2:
                        continue  # Missing output is deliberately unassessed.
                    assessment = {
                        "item_id": item["item_id"],
                        "present": True,
                        **dict.fromkeys(DIMENSIONS, "pass"),
                        "unit_keys": dict.fromkeys(item["unit_ids"], "pass"),
                        "verifier_accepted": True,
                    }
                    if arm == "A" and (index == 0 or len(item["unit_ids"]) == 4 and index == 12):
                        assessment["unit_keys"][item["unit_ids"][0]] = "fail"
                        assessment["key"] = "fail"
                    assessments.append(assessment)
                metrics = dict.fromkeys(METRICS)
                metrics.update(
                    teacher_minutes=(6 if arm == "A" else 5) if status == "complete" else None,
                    attempts=0 if status == "unsupported" else 1,
                    latency_seconds=2 if arm == "A" else 3,
                )
                rows.append(
                    {
                        "schema_version": 1,
                        "case_id": case["case_id"],
                        "repeat": repeat,
                        "arm": arm,
                        "protocol_sha256": protocol_hash,
                        "build_sha": arm.lower() * 40,
                        "effective_mode": "synthetic_stub",
                        "status": status,
                        "planned_ids": planned_ids(case),
                        "item_assessments": assessments,
                        "metrics": metrics,
                    }
                )
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path, required=True, help="new JSONL file; never overwrite"
    )
    args = parser.parse_args()
    protocol_path = HERE / "protocol.json"
    protocol, protocol_hash = load_protocol(protocol_path)
    rows = demo_rows(protocol, protocol_hash)
    with args.output.open("x", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, allow_nan=False) + "\n")
    result = score(protocol_path, args.output)
    print(
        json.dumps(
            {
                "synthetic_only": True,
                "rows": len(result["runs"]),
                "protocol_sha256": protocol_hash,
                "status_counts": {
                    arm: {
                        status: sum(row["status"] == status and row["arm"] == arm for row in rows)
                        for status in sorted({row["status"] for row in rows})
                    }
                    for arm in protocol["arms"]
                },
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
