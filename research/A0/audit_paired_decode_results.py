#!/usr/bin/env python3
"""Fail-closed paired baseline/preflight result auditor for P02.6.8."""
from __future__ import annotations
import argparse
import json
import math
import re
from collections import defaultdict
from pathlib import Path

from jsonschema import Draft202012Validator

HEX64 = re.compile(r"^[0-9a-f]{64}$")
PIPELINES = ("baseline", "preflight")
PAIR_FIELDS = ("expected_payload_sha256", "execution_order", "environment_id", "repetition")


def load_jsonl(path: Path):
    rows = []
    with path.open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                rows.append((line_no, json.loads(line)))
            except json.JSONDecodeError as exc:
                raise ValueError(f"line {line_no}: invalid JSON: {exc.msg}") from exc
    return rows


def audit_rows(rows, schema):
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    errors, warnings, pairs = [], [], []
    grouped = defaultdict(dict)
    seen = set()

    for line_no, row in rows:
        if not isinstance(row, dict):
            errors.append(f"line {line_no}: record must be an object")
            continue
        for error in validator.iter_errors(row):
            errors.append(f"line {line_no}: schema: {error.message}")

        required = ("capture_id", "run_id", "repetition", "pipeline")
        if any(k not in row for k in required):
            continue
        key = (row["capture_id"], row["run_id"], row["repetition"])
        pipeline = row["pipeline"]
        if pipeline not in PIPELINES:
            continue
        unique = key + (pipeline,)
        if unique in seen:
            errors.append(f"line {line_no}: duplicate {pipeline} row for pair {key}")
            continue
        seen.add(unique)
        grouped[key][pipeline] = (line_no, row)

        expected = row.get("expected_payload_sha256")
        output = row.get("output_payload_sha256")
        status = row.get("status")
        claimed = row.get("exact_match")
        actual = (
            status == "VERIFIED"
            and isinstance(expected, str) and HEX64.fullmatch(expected) is not None
            and isinstance(output, str) and HEX64.fullmatch(output) is not None
            and output == expected
        )
        if isinstance(claimed, bool) and claimed != actual:
            errors.append(
                f"line {line_no}: exact_match={claimed} disagrees with independently "
                f"computed value {actual} from status and payload hashes"
            )
        if status == "VERIFIED" and not actual:
            errors.append(
                f"line {line_no}: VERIFIED is not exact recovery: output digest "
                "is absent, malformed or differs from expected digest"
            )

    for key, members in sorted(grouped.items(), key=lambda item: str(item[0])):
        missing = [p for p in PIPELINES if p not in members]
        if missing:
            errors.append(f"pair {key}: missing partner row(s): {', '.join(missing)}")
            continue
        base_line, baseline = members["baseline"]
        pre_line, preflight = members["preflight"]
        inconsistent = []
        for field in PAIR_FIELDS:
            if baseline.get(field) != preflight.get(field):
                inconsistent.append(field)
        if inconsistent:
            errors.append(
                f"pair {key}: baseline/preflight metadata differs: "
                + ", ".join(inconsistent)
            )
            continue
        base_hash = baseline.get("expected_payload_sha256")
        pre_hash = preflight.get("expected_payload_sha256")
        base_out = baseline.get("output_payload_sha256")
        pre_out = preflight.get("output_payload_sha256")
        base_exact = (
            baseline.get("status") == "VERIFIED"
            and isinstance(base_hash, str) and base_out == base_hash
        )
        pre_exact = (
            preflight.get("status") == "VERIFIED"
            and isinstance(pre_hash, str) and pre_out == pre_hash
        )
        discordant = (
            baseline.get("status") != preflight.get("status")
            or base_exact != pre_exact
            or base_out != pre_out
        )
        if discordant:
            warnings.append(
                f"pair {key}: baseline/preflight outcomes are discordant; "
                "retain both rows and block equivalence claims"
            )
        b_latency, p_latency = baseline.get("latency_ms"), preflight.get("latency_ms")
        ratio = (
            p_latency / b_latency
            if isinstance(p_latency, (int, float)) and not isinstance(p_latency, bool)
            and isinstance(b_latency, (int, float)) and not isinstance(b_latency, bool)
            and math.isfinite(p_latency) and math.isfinite(b_latency)
            and p_latency > 0 and b_latency > 0
            else None
        )
        pairs.append({
            "capture_id": key[0], "run_id": key[1], "repetition": key[2],
            "baseline_line": base_line, "preflight_line": pre_line,
            "baseline_status": baseline.get("status"),
            "preflight_status": preflight.get("status"),
            "baseline_exact_match": base_exact, "preflight_exact_match": pre_exact,
            "discordant": discordant, "latency_ratio_preflight_over_baseline": ratio,
        })

    return {
        "ok": not errors and not warnings,
        "rows": len(rows),
        "complete_pairs": len(pairs),
        "discordant_pairs": sum(1 for p in pairs if p["discordant"]),
        "pairs": pairs,
        "warnings": warnings,
        "errors": errors,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path, help="paired decoder result JSONL")
    parser.add_argument("--schema", type=Path, required=True, help="paired result JSON Schema")
    args = parser.parse_args(argv)
    try:
        rows = load_jsonl(args.results)
        schema = json.loads(args.schema.read_text(encoding="utf-8"))
        result = audit_rows(rows, schema)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        result = {"ok": False, "rows": 0, "complete_pairs": 0, "discordant_pairs": 0,
                  "pairs": [], "warnings": [], "errors": [str(exc)]}
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
