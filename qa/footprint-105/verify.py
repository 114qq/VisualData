"""Reconcile the two Windows file counters and the warm activation measurements."""

from hashlib import sha256
import json
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent / "evidence"


def require(value, msg):
    if not value:
        raise ValueError(msg)


def verify():
    data = json.loads((ROOT / "storage.json").read_bytes())
    totals = data["totals"]
    large = data["large"]
    require(len(large) == 13 and totals["logical"] == 279176512, "Windows inputs")
    saved = totals["plain_allocated"] - totals["ntfs_allocated"]
    require(saved == sum(x["plain_allocated"] - x["ntfs_allocated"] for x in large.values()),
            "Allocation delta")
    print("13 files account for all", saved, "bytes of allocation difference")
    a = json.loads((ROOT / "timing.json").read_bytes())
    order = [("plain", "ntfs"), ("ntfs", "plain")] * 3
    require([(t["pair"], t["volume"]) for t in a["trials"]] ==
            [(i, key) for i, pair in enumerate(order) for key in pair], "Pair order")
    inputs = [*a["profiles"].values(), *a["trials"]]
    require(len({r["png_sha256"] for r in inputs}) == 1, "PNG mismatch")
    reference = sha256(bytes.fromhex("00 ff 80 0d 0a 41 00")).hexdigest()
    names = {"start", "encode", "decode", "save_png", "save_bytes", "reject"}
    for r in inputs:
        require(r["payload_sha256"] == reference and r["runs"].keys() == names, "Bad trial")
        for key, row in r["runs"].items():
            require(row["exit"] == int(key == "reject"), "Unexpected operation exit")
    for key in ("plain", "ntfs"):
        for operation, row in a["profiles"][key]["runs"].items():
            require(row["samples"] > 0 and row["mapped"], "Missing mapping observation")
            print(key, operation, "cv2", any(p.endswith("cv2.pyd") for p in row["mapped"]),
                  "OpenBLAS", any("openblas" in p for p in row["mapped"]))
        rows = [r["runs"] for r in a["trials"] if r["volume"] == key]
        result = {op: round(median(x[op]["ms"] for x in rows), 2) for op in names}
        require(result == a["medians_ms"][key], "Median mismatch")
    jobs = (ROOT / "run.txt").read_text().splitlines()
    require(sum(line.endswith(" exit=0") for line in jobs) == 9 and jobs[-1] == "exit=0",
            "Acceptance")
    for engine in ("chromium", "firefox", "webkit"):
        lines = (ROOT / (engine + ".txt")).read_text(encoding="utf-8").splitlines()
        require(f"PASS {engine}" in lines and f"PASS {engine}-mobile" in lines, engine)
    print("PASS 12 timed trials, 2 profiles, 9 acceptance commands, 6 browser cases")


if __name__ == "__main__":
    verify()
