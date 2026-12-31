"""Recompute summary values from the saved local results, without running the codec."""

import json
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent / "evidence"


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def main():
    doc = json.loads((HERE / "paired.json").read_bytes())
    check(doc["base"]["files"] == doc["candidate"]["files"] == 1273, "Pair shape")
    for name in ("base", "candidate"):
        build = doc[name]
        check(list(build["changed"]) == ["vdcode-codec.exe"], "Unexpected build difference")
        for key in ("oversize", "exists", "missing", "valid"):
            series = build["ms"][key]
            check(len(series) == 6 and min(series) > 0, "Timing count")
            check(round(median(series), 2) == build["median_ms"][key], "Mismatched median")
            libs = build["observed"][key]
            expected = name == "base" or key == "valid"
            check(("cv2.pyd" in libs) == expected and
                  any("openblas" in path for path in libs) == expected, "Unexpected mapping")
    before, after = doc["base"], doc["candidate"]
    delta = after["changed"]["vdcode-codec.exe"][0] - before["changed"]["vdcode-codec.exe"][0]
    check(after["bytes"] - before["bytes"] == delta == 71, "Package size change")
    print("PASS both inventories, eight medians and observed module sets")
    for name in ("before-01", "after-01", "pair-01", "pair-02", "pair-03", "decoder-01",
                 "source-01", "new-bridge-01", "new-cli-01", "new-bridge-02", "new-cli-02",
                 "base-build-01", "new-build-01", "base-build-02", "new-build-02",
                 "locked-01", "locked-02"):
        expected = int(name in ("before-01", "pair-01", "pair-02", "locked-01"))
        lines = (HERE / (name + ".txt")).read_text(encoding="utf-8").splitlines()
        check(lines[-1] == f"exit={expected}", name)
    control = (HERE / "locked-02.txt").read_text(encoding="utf-8").splitlines()
    for lib in ("cv2.pyd", "*openblas*.dll"):
        check(f"candidate {lib} 3314 child_exit 1 one stderr capacity JSON" in control, lib)
        check(any(row.startswith(f"base {lib} 3314 child_exit 1 expected ImportError")
                  for row in control), lib)
    ui = (HERE / "godot" / "run.txt").read_text(encoding="utf-8").splitlines()
    check(len(ui) == len(set(ui)) == 17 and all(line.endswith("exit=0 alerts=0") for line in ui), "UI")
    print("PASS expected prior failures and 17 Godot exits including import and launch")
    codec = doc["candidate"]["changed"]["vdcode-codec.exe"][1]
    for engine in ("chromium", "firefox", "webkit"):
        lines = (HERE / f"browser-{engine}-01.txt").read_text(encoding="utf-8").splitlines()
        check(lines[-1] == "exit=0", engine)
        for mobile in ("", "-mobile"):
            case = engine + mobile
            check("PASS " + case in lines, case)
            r = json.loads((HERE / "web" / (case + ".json")).read_bytes())
            check(r["codec_sha256"] == codec and r["status"] == "passed" and not r["errors"], case)
            check(r["requests_during_roundtrip"] == 0 and r["offline_reload_ms"] >= 0, case)
            cases = [("text", 44), ("binary", 7)] if mobile else [
                ("text", 44), ("empty", 0), ("binary", 7), ("bom-mixed", 31), ("max", 3313)]
            check(r["engine"] == engine and r["mobile_emulation"] == bool(mobile), case)
            check([(run["case"], run["input_bytes"]) for run in r["runs"]] == cases, case)
            for run in r["runs"][1:]:
                check(run["input_sha256"] == run["sha256"] and
                      run["input_bytes"] == run["output_bytes"], case)
    print("PASS 6 reciprocal browser cases using the benchmarked candidate")


if __name__ == "__main__":
    main()
