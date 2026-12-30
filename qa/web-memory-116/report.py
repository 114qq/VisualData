"""Review three complete cold sessions per viewport. Never silently exclude failed runs."""
import argparse
from collections import Counter
import json
from pathlib import Path
from statistics import median

from measure import INVENTORY, SETTLE_MS, SOURCE, STAGES, check

METRICS = ("rss", "private", "uss")
MIB = 1048576


def validate(r):
    check(r["status"] == "passed" and r["source"] == SOURCE and r["inventory"] == INVENTORY, "Input drift")
    check(r["settle_ms"] == SETTLE_MS and tuple(s["stage"] for s in r["samples"]) == STAGES, "Stage drift")
    for key, size, h in (("roundtrip", 44, "73c2a65fba40328cedf8f3634deee82eff38b7ed5813af4a76cc044eeec44c6a"),
                         ("offline_max", 3313, "a49f5fc3eaf7fa9e0a5c8c9e0a3501b71e6c1eae258f9fe76d90b4170430f397")):
        check(r["checks"][key] == dict(length=size, sha256=h, processing_requests=0), "Fixture drift")
    for s in r["samples"]:
        procs = s["processes"]
        check(not s["skipped"] and len({p["pid"] for p in procs}) == len(procs), "Process coverage")
        roles = Counter(p["role"] for p in procs)
        check(roles["driver"] == roles["browser"] == 1 and roles["renderer"] >= 1, "Process roles")
        check(all(type(p[k]) == int and p[k] >= 0 for p in procs for k in METRICS), "Unknown measurement")
        mem = s["document_wasm_bytes"]
        check(mem == [] if s["stage"] == "blank" else len(mem) == 1 and mem[0] > 0 and mem[0] % 65536 == 0,
              "Unexpected Wasm measurement")


def total(sample, field, role=None):
    return sum(p[field] for p in sample["processes"] if role is None or p["role"] == role)


def fmt(seq):
    return f"{median(seq)/MIB:.1f}"


def report(folder):
    runs = [json.loads(path.read_bytes()) for path in sorted(folder.glob("*.json"))]
    check(len(runs) == 6 and len({r["chrome"] for r in runs}) == 1, "Need six same-version runs")
    for run in runs:
        validate(run)
    print("# #118 · #116 本机 Chrome 分进程实测\n")
    print("单位 MiB。每项取三次中位数。Δ 为同一轮相对空白页的差值再取中位数。")
    print("RSS 包含共享页。private 为私有提交量，USS 为独占驻留量。最后一列单列当前页面线性内存，不能加到任一列。")
    for mode in ("desktop", "mobile-emulation"):
        selected = [r for r in runs if r["mode"] == mode]
        check(sorted(r["attempt"] for r in selected) == [1, 2, 3], "Missing session")
        print(f"\n## {mode}\n")
        print("| 阶段 | RSS 合计 | private | USS | Δ private | Δ USS | USS 最小–最大 | Wasm |")
        print("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
        for index, stage in enumerate(STAGES):
            group = [r["samples"][index] for r in selected]
            values = [fmt([total(s, k) for s in group]) for k in METRICS]
            delta = [fmt([total(s, k)-total(r["samples"][0], k) for r, s in zip(selected, group)])
                     for k in ("private", "uss")]
            uss = [total(s, "uss") / MIB for s in group]
            wasm = fmt([sum(s["document_wasm_bytes"]) for s in group]) if index else "—"
            print("| " + " | ".join([stage, *values, *delta, f"{min(uss):.1f}–{max(uss):.1f}", wasm]) + " |")
        print("\n| 进程类型 / USS | " + " | ".join(STAGES) + " |")
        print("| --- | " + " ---: |" * len(STAGES))
        for role in sorted({p["role"] for r in selected for s in r["samples"] for p in s["processes"]}):
            values = [fmt([total(r["samples"][i], "uss", role) for r in selected]) for i in range(len(STAGES))]
            print("| " + " | ".join([role, *values]) + " |")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    report(cli.parse_args().folder)
