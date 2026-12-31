"""Recheck the committed #105 delivery evidence without running a package."""
import csv
import json
from pathlib import Path

# Importing repack sets the path for the shared #127 checks.
from repack import BASE, EXE, DLL, WIN_TREE, check
from accept import startup_log_ok
from budget import BASE as INVENTORY
from verify_results import verify_acceptance

EVIDENCE = Path(__file__).resolve().parent / "evidence"


def log(name):
    return (EVIDENCE / (name + ".txt")).read_text(encoding="utf-8")


def verify():
    original = json.loads((INVENTORY / "summary.json").read_bytes())["candidates"]["windows"]
    with (INVENTORY / "files.csv").open(encoding="utf-8", newline="") as f:
        inventory = {row["path"]: row for row in csv.DictReader(f)}
    for level in (5, 7, 9):
        report = json.loads((EVIDENCE / f"level-{level}.json").read_bytes())
        check(report["source_sha256"] == original["sha256"] == BASE, "Source drift")
        check(report["seven_exe"] == EXE and report["seven_dll"] == DLL, "Tool drift")
        check(f"-mx={level}" in report["options"], "Level mismatch")
        tree = report["input_tree"]
        check(tree["tree_sha256"] == WIN_TREE and tree["raw_bytes"] == original["raw"], "Tree drift")
        check(report["files"] == original["entries"] == sum(report["methods"].values()), "Count drift")
        check(original["zip_bytes"] == report["source_bytes"] == report["candidate_bytes"] + report["saved"],
              "Size mismatch")
        check(report["saved"] == report["structure_bytes_saved"] + report["compressed_data_saved"],
              "Overhead mismatch")
        for item in report["largest_original_members"]:
            check(item["candidate"] + item["saved"] == item["baseline"]
                  == int(inventory[item["path"]]["deflate6"]), "Member size mismatch")
        capture = log("compress-02" if level == 9 else f"compress-level{level}-01")
        check(report["candidate_sha256"] in capture and capture.endswith("exit=0\n"), "Packaging failure")
        print(level, report["candidate_bytes"], "bytes, saving", report["saved"], "bytes")
    repeat = log("compare-01").splitlines()[0]
    check(repeat == "candidate {candidate_sha256} {candidate_bytes} saved {saved}".format(**report),
          "Repeat mismatch")
    for name in ("tar", "winps", "pwsh"):
        result = log("extract-" + name + "-01")
        check(WIN_TREE in result and " exit=0\n" in result and "compare_exit=0\n" in result, name)
    for level in (5, 7):
        for stage in ("native", "files", "smoke", "cli", "post"):
            text = log(f"{stage}-level{level}-01")
            check(text.endswith("exit=0\n"), f"Level {level} {stage}")
            if stage in ("files", "post"):
                check(WIN_TREE in text, "Unexpected extracted tree")
            if stage == "smoke":
                check(startup_log_ok(text.encode()), "Unconfirmed launch")
    for name in ("old", "fixed"):
        result = log(f"boot-{name}-01")
        check(result.endswith("exit=0\n") and startup_log_ok(result.encode()) == (name == "fixed"),
              "Startup control mismatch")
    verify_acceptance(EVIDENCE / "accept", {path: item["sha256"] for path, item in inventory.items()})
    print("PASS repeat, five extractions, two boot controls, nine commands and six browser reports")


if __name__ == "__main__":
    verify()
