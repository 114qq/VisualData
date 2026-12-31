"""Check the saved container and reciprocal results without launching the binaries."""

import csv
import json
from pathlib import Path

from accept import WEB_TREE, WIN_TREE, startup_log_ok
from budget import BASE
from containers import BASE as ZIP_SHA, WEB, check

EVIDENCE = Path(__file__).resolve().parent / "evidence"


def verify_acceptance(folder, hashes):
    check(startup_log_ok((folder / "start.txt").read_bytes()), "Boot diagnostics")
    rows = (folder / "run.txt").read_text(encoding="utf-8").splitlines()
    cases = ("start", "launcher", "bridge", "cli", "guide", "sample", "chromium", "firefox", "webkit")
    check([c + " exit=0" for c in cases] == [line for line in rows if " exit=" in line],
          "Missing or failed command")
    check(rows[-2:] == ["PASS all nine commands and post-run byte checks", "exit=0"], "Post-run check")
    for engine in cases[-3:]:
        for mobile in (False, True):
            name = engine + ("-mobile" if mobile else "")
            obj = json.loads((folder / f"{name}.json").read_bytes())
            check(obj["engine"] == engine and obj["mobile_emulation"] == mobile, name)
            check(obj["status"] == "passed" and not obj["errors"] and
                  obj["requests_during_roundtrip"] == 0 and obj["offline_reload_ms"] >= 0, name)
            check(obj["network"]["wasm_requests"] == 1 and obj["reference"] == "Windows executable", name)
            for k, path in (("codec", "Windows/codec/vdcode-codec.exe"),
                            ("wasm", "Web/index.wasm"), ("pck", "Web/index.pck")):
                check(obj[k + "_sha256"] == hashes[path], path)
            expected = ["text", "binary"] if mobile else ["text", "empty", "binary", "bom-mixed", "max"]
            check([r["case"] for r in obj["runs"]] == expected, name)
            for r in obj["runs"][1:]:
                check(r["input_bytes"] == r["output_bytes"] and r["input_sha256"] == r["sha256"], name)


def verify():
    data = json.loads((EVIDENCE / "measure.json").read_bytes())
    check(data["windows"]["tree_sha256"] == WIN_TREE and data["web"]["tree_sha256"] == WEB_TREE,
          "Wrong extracted trees")
    check(data["web_zip_sha256"] == WEB and data["archives"]["zip6"]["sha256"] == ZIP_SHA,
          "Wrong input ZIPs")
    with (BASE / "files.csv").open(encoding="utf-8", newline="") as f:
        hashes = {item["path"]: item["sha256"] for item in csv.DictReader(f)}
    for name in ("zip6", "zip9", "web"):
        item = json.loads((EVIDENCE / f"budget-{name}.json").read_bytes())
        expected = data["web" if name == "web" else "windows"]
        check(item["files"] == expected["files"] and item["unpacked_bytes"] == expected["raw_bytes"]
              and not item["review"], "Baseline or budget drift")
        if name != "web":
            check(item["download_bytes"] == data["archives"][name]["bytes"], "ZIP size")
    for variant in ("zip9", "seven"):
        folder = EVIDENCE / variant
        verify_acceptance(folder, hashes)
        print(variant, "9 command exits, 6 viewport checks, pinned codec and Web hashes verified")


if __name__ == "__main__":
    verify()
