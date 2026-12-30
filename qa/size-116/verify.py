"""Cross-check the recorded #105 split, browser and transfer evidence. No binary execution."""
import csv
from hashlib import sha256
import json
from pathlib import Path
from sys import argv
from zipfile import ZipFile

from split import check, digest, group, select, PIN


ROOT = Path(__file__).resolve().parent / "evidence"
TARGETS = ("/index.wasm", "/index.pck", "/index.js", "/app.js")


def read(name):
    return json.loads((ROOT / name).read_bytes())


def inventory():
    summary = read("summary.json")
    check(summary["source_sha256"] == PIN and summary["source_entries"] == {"0": 1384}, "Source")
    with (ROOT / "files.csv").open(encoding="utf8", newline="") as handle:
        files = list(csv.DictReader(handle))
    check(len(files) == len({f["path"] for f in files}) == 1384, "Entry count")
    for f in files:
        check(group(f["path"]) == f["group"] and f["raw"] == f["stored"], "Grouping or storage")
    check(set(summary["groups"]) == {f["group"] for f in files}, "Groups")
    for name, info in summary["groups"].items():
        rows = sorted((f for f in files if f["group"] == name), key=lambda x: x["path"])
        index = "".join(f'{r["sha256"]}  {r["path"]}\n' for r in rows)
        check(len(rows) == info["entries"], name)
        for key in ("raw", "stored", "deflate6"):
            check(sum(int(r[key]) for r in rows) == info[key], key)
        print(name, "index SHA-256", sha256(index.encode()).hexdigest())
    for name in ("windows", "web", "owner"):
        info = summary["candidates"][name]
        rows = [f for f in files if select(name, f["path"])]
        check(len(rows) == info["entries"] and sum(int(f["raw"]) for f in rows) == info["raw"], name)
        print(name, "ZIP overhead", info["zip_bytes"] - sum(int(f["deflate6"]) for f in rows))
    return {r["path"]: r for r in files}


def qa(files):
    for kind in ("paired", "owner"):
        for folder, count in (("core", 6), ("results", 3)):
            lines = (ROOT / kind / folder / "run.txt").read_text().splitlines()
            check(len(set(lines)) == count and all(line.endswith(" exit=0") for line in lines), kind)
        for engine in ("chromium", "firefox", "webkit"):
            for mobile in (False, True):
                name = engine + ("-mobile" if mobile else "")
                result = read(f"{kind}/results/{name}.json")
                check(result["engine"] == engine and result["mobile_emulation"] == mobile, name)
                check(result["status"] == "passed" and not result["errors"], name)
                check(result["requests_during_roundtrip"] == 0 and result["network"]["wasm_requests"] == 1, name)
                check(result["reference"] == "Windows executable" and "offline_reload_ms" in result, name)
                for key, path in (("codec", "Windows/codec/vdcode-codec.exe"),
                                  ("wasm", "Web/index.wasm"), ("pck", "Web/index.pck")):
                    check(result[key + "_sha256"] == files[path]["sha256"], key)
                cases = ["text", "binary"] if mobile else ["text", "empty", "binary", "bom-mixed", "max"]
                check([r["case"] for r in result["runs"]] == cases, name)
                for r in result["runs"][1:]:
                    check(r["input_sha256"] == r["sha256"] and r["input_bytes"] == r["output_bytes"], name)
        print(kind, "6 core exits, 3 browser exits, 6 viewport reports")


def network(files):
    expected = {k: files["Web" + k]["sha256"] for k in TARGETS}
    for mode in ("identity", "gzip", "br"):
        report = read(f"network2/{mode}.json")
        check(report["mode"] == mode and report["status"] == "passed", mode)
        cold = report["cold_server"]
        check(sum(r["body_bytes"] for r in cold) == report["cold_body_bytes"], mode)
        check(sum(r["decoded"] for r in cold) == report["cold_decoded_bytes"], mode)
        check(report["offline_cache"] == expected and report["offline_origin_requests"] == 0, mode)
        check(report["offline_check"]["sha256"] ==
              "ba09cf45aa551fad969c68a21ca6586ced61e2e35bfa1d06970b83ae9e6a6c2e", mode)
        for path, sha in expected.items():
            app = [r for r in report["network"] if r["path"] == path]
            probe = report["separate_direct_probe"][path]
            check(app and all(r["decoded_sha256"] == sha and r["content_encoding"] == mode
                              and r["status"] == 200 for r in app), path)
            check(probe["decoded_sha256"] == sha and probe["decoded_bytes"] == int(files["Web" + path]["raw"]), path)
            check(probe["cdp_encoded_data_length"] >= probe["encoded_body"], path)
            requests = [r for r in cold if r["asset"] == path]
            check(requests and all(r["body_bytes"] == probe["encoded_body"] for r in requests), path)
            if path == "/index.wasm":
                check(len(requests) == 1 and app[0]["mime"] == "application/wasm", path)
                worker = [r for r in report["worker_timing"] if r["path"] == path]
                check(len(worker) == 1 and worker[0]["encoded"] == probe["encoded_body"]
                      and worker[0]["decoded"] == probe["decoded_bytes"], path)
        print(mode, len(cold), "bodies", report["cold_body_bytes"], "bytes. Offline and decoded hashes verified")


def local(files, extracted, template):
    for kind, info in read("summary.json")["candidates"].items():
        path = extracted / (kind + ".zip")
        check(digest(path) == info["sha256"] and path.stat().st_size == info["zip_bytes"], kind)
        with ZipFile(path) as z:
            check({m.filename: m.compress_size for m in z.infolist()} ==
                  {k: int(row["deflate6"]) for k, row in files.items() if select(kind, k)}, kind)
    print("Verified 3 local ZIPs and their compressed member sizes")
    with ZipFile(template) as z:
        wasm = z.read("godot.wasm")
    check(wasm == (extracted / "web/Web/index.wasm").read_bytes()
          and sha256(wasm).hexdigest() == files["Web/index.wasm"]["sha256"], "Template bytes")
    print("Release template ZIP", template.stat().st_size, digest(template))
    print("Identical godot.wasm and index.wasm", len(wasm), sha256(wasm).hexdigest())


if __name__ == "__main__":
    check(len(argv) in (1, 3), "Usage: verify.py [split-directory web_nothreads_release.zip]")
    data = inventory()
    qa(data)
    network(data)
    if len(argv) == 3:
        local(data, Path(argv[1]), Path(argv[2]))
