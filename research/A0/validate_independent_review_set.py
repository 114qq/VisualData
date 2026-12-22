#!/usr/bin/env python3
"""Validate an independent multi-AI review set and its report artifacts."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from pathlib import Path

from jsonschema import Draft202012Validator

def validate_review_set(package, schema, root: Path):
    Draft202012Validator.check_schema(schema)
    errors = [
        f"schema: {error.message}"
        for error in Draft202012Validator(schema).iter_errors(package)
    ]
    if errors:
        return {"ok": False, "status": "invalid", "independent_reviewers": 0, "errors": errors}

    target = package["target_commit"]
    author = package["author_id"]
    seen_reviewers, seen_sessions, providers = set(), set(), set()
    independent = 0

    for index, review in enumerate(package["reviews"], 1):
        prefix = f"reviews[{index - 1}]"
        reviewer = review["reviewer_id"]
        if reviewer == author:
            errors.append(f"{prefix}: author cannot review their own work")
        if reviewer in seen_reviewers:
            errors.append(f"{prefix}: duplicate reviewer_id {reviewer}")
        if review["session_id"] in seen_sessions:
            errors.append(f"{prefix}: duplicate session_id {review['session_id']}")
        seen_reviewers.add(reviewer)
        seen_sessions.add(review["session_id"])

        if review["reviewed_commit"] != target:
            errors.append(f"{prefix}: reviewed_commit does not match target_commit")
        if not review["clean_checkout"]:
            errors.append(f"{prefix}: independent review requires clean_checkout=true")
        if not review["fresh_context"]:
            errors.append(f"{prefix}: independent review requires fresh_context=true")
        if not review["no_shared_conclusions"]:
            errors.append(f"{prefix}: reviewers must not share conclusions before review")
        if review["verdict"] != "abstain":
            independent += 1
            providers.add(review["provider"])

        relative = Path(review["report_path"])
        if relative.is_absolute() or ".." in relative.parts:
            errors.append(f"{prefix}: unsafe report_path")
            continue
        try:
            root_resolved = root.resolve(strict=True)
            report = (root_resolved / relative).resolve(strict=True)
        except (OSError, RuntimeError, ValueError):
            errors.append(f"{prefix}: report artifact is missing or unreadable")
            continue
        try:
            report.relative_to(root_resolved)
        except ValueError:
            errors.append(f"{prefix}: report_path resolves outside the review root")
            continue
        try:
            if not report.is_file():
                raise OSError("report must be a regular file")
            digest = hashlib.sha256(report.read_bytes()).hexdigest()
        except OSError:
            errors.append(f"{prefix}: report artifact is missing or unreadable")
            continue
        if digest != review["report_sha256"]:
            errors.append(f"{prefix}: report_sha256 does not match artifact bytes")

    if package["status"] == "reviewed":
        if independent < 2:
            errors.append("reviewed status requires at least two non-abstaining reviewers")
        if len(providers) < 2:
            errors.append("reviewed status requires reviewers from at least two providers")
        if len(seen_reviewers) != len(package["reviews"]):
            errors.append("reviewer identities must be unique")

    return {
        "ok": not errors,
        "status": package["status"] if not errors else "invalid",
        "independent_reviewers": independent,
        "provider_count": len(providers),
        "errors": errors,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review_set", type=Path)
    parser.add_argument("--schema", type=Path, required=True)
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args(argv)
    try:
        package = json.loads(args.review_set.read_text(encoding="utf-8"))
        schema = json.loads(args.schema.read_text(encoding="utf-8"))
        result = validate_review_set(package, schema, args.root)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        result = {"ok": False, "status": "invalid", "independent_reviewers": 0,
                  "errors": [str(exc)]}
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
