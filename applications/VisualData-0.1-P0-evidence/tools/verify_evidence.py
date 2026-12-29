"""Check a saved #53 handoff with Python 3.10+ using only the standard library."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(path):
    return json.loads((EVIDENCE / path).read_bytes())


def check_files(files):
    seen = set()
    for item in files:
        name = item["path"]
        path = (ROOT / name).resolve(strict=True)
        require(path.is_relative_to(ROOT) and path.is_file(), name)
        require(name not in seen, f"Duplicate path {name}")
        seen.add(name)
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        require(actual == item["sha256"], f"Digest mismatch for {name}")
    expected = {
        p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts and p != EVIDENCE / "manifest.json"
    }
    require(seen == expected, f"Inventory differs by {seen ^ expected}")


def check_lengths():
    with (EVIDENCE / "local/payload-lengths.csv").open(encoding="utf8", newline="") as source:
        rows = list(csv.DictReader(source))
    require(sorted(int(r["length"]) for r in rows) == list(range(3315)), "Length coverage")
    for row in rows:
        n = int(row["length"])
        data = bytes((i * 37 + n) % 256 for i in range(n))
        digest = hashlib.sha256(data).hexdigest()
        require(row["source_sha256"] == digest, f"Source digest at {n}")
        expected = ("rejected", "") if n == 3314 else ("exact", digest)
        require((row["outcome"], row["recovered_sha256"]) == expected, f"Result at {n}")


def check_exchange(product):
    report = load("interchange/manifest.json")
    require(report["source_commit"] == product and not report["errors"], "Wrong audit")
    require(report["status"] == "passed" and len(report["rows"]) == 10, "Incomplete audit")
    sizes = {"empty": 0, "binary": 7, "bom-mixed": 34, "maximum": 3313, "oversize": 3314}
    expected = {(os, name) for os in ("Windows", "Linux") for name in sizes}
    for row in report["rows"]:
        source, target, name = row["producer"], row["consumer"], row["fixture"]
        expected.remove((source, name))
        require({source, target} == {"Windows", "Linux"}, "Expected distinct platforms")
        for role in ("producer", "consumer"):
            digest = report["packages"][row[role]]["package_sha256"]
            require(row[role + "_package_sha256"] == digest, "Unexpected package")
        require(row["source_bytes"] == sizes[name], name)
        if name == "oversize":
            require(row["result"] == "rejected" and row["recovered_bytes"] is None
                    and row["recovered_sha256"] is None, name)
        else:
            require(row["byte_exact"] is True and row["result"] == "passed", name)
            require(row["source_sha256"] == row["recovered_sha256"]
                    and row["source_bytes"] == row["recovered_bytes"], name)
    require(not expected, "Missing exchange cases")


def main():
    manifest = load("manifest.json")
    product = manifest["product_commit"]
    check_files(manifest["artifacts"])
    check_lengths()
    check_exchange(product)
    local = load("local/manifest.json")
    require(local["source"] == product and len(local["tests"]) == 23, "Local suite")
    for case in local["tests"]:
        require(case["passed"] and case["exit"] == 0, case["log"])
        log = (EVIDENCE / "local" / case["log"]).read_bytes()
        require(hashlib.sha256(log).hexdigest() == case["sha256"], case["log"])
    for tag, sha, count in (("product", product, 10), ("qa", manifest["qa_commit"], 4)):
        runs = load(f"hosted/{tag}-jobs.json")
        require(all(r["source"] == sha and r["conclusion"] == "success" for r in runs), tag)
        jobs = [j for run in runs for j in run["jobs"]]
        require(len(jobs) == count and all(j["conclusion"] == "success" for j in jobs), tag)
    print("Verified file hashes, 3315 lengths, 10 exchange cases, 23 local results and 14 hosted jobs")


if __name__ == "__main__":
    main()
