"""Check recorded request identities, terminal byte counters and local server records."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent / "evidence"


def check(value, reason):
    if not value:
        raise ValueError(reason)


def results(name):
    text = (BASE / (name + ".txt")).read_text(encoding="utf-8")
    check(text.endswith("exit=0\n"), name)
    return text


def verify(name, limited):
    doc, end = json.JSONDecoder().raw_decode(results(name))
    suffix = results(name)[end:].strip().splitlines()
    check(suffix == (["Origin quota reset", "exit=0"] if limited else ["exit=0"]), name)
    check(doc["limit"] == (2097152 if limited else 0) and not doc["errors"], name)
    rows = doc["observations"]
    check(len(rows) == 2 and {r["target"] for r in rows} == {"page", "service_worker"}, name)
    check(len({r["requestId"] for r in rows}) == 2, name)
    for row in rows:
        cached = row["target"] == "page" and not limited
        check(row["fromServiceWorker"] is cached and row["fromDiskCache"] is cached, name)
        check(row["type"] == "Fetch" and row["initiator"] == "script", name)
        check(row["encoding"] == "gzip" and row["status"] == 200 and "failure" not in row, name)
        check(int(row["contentLength"]) == 9436629, name)
        check(row["encodedDataLength"] == (0 if cached else 9436851), name)
    lengths = doc["serverBodyLengths"]
    check(lengths == [9436629] * (2 if limited else 1), name)
    total = sum(row["encodedDataLength"] for row in rows)
    print(name, "server body sum", sum(lengths), "CDP encoded sum", total)
    return total


if __name__ == "__main__":
    for trial in ("01", "02", "03"):
        quota = verify("quota-" + trial, True)
        normal = verify("normal-" + trial, False)
        check(quota == 2 * normal, trial)
    check("PASS 7 controlled lifecycle cases with real timeout" in results("lifecycle-01"), "wait")
    check("PASS reload online" in results("update-01"), "update")
    print("PASS six local traces, seven lifecycle cases and failed update control")
