"""Check the pinned owner, Web and Windows downloads, PCK script payloads and hosted QA."""
from argparse import ArgumentParser
from io import BytesIO
import json
from pathlib import Path
from struct import unpack_from
from zipfile import ZipFile

from compare import digest, require


def pck(raw):
    require(raw[:4] == b"GDPC" and unpack_from("<I", raw, 4)[0] == 3, "Expected Godot PCK v3")
    base, table = unpack_from("<QQ", raw, 24)
    count, = unpack_from("<I", raw, table)
    head = table + 4
    rows = {}
    for _ in range(count):
        size, = unpack_from("<I", raw, head)
        head += 4
        key = raw[head:head + size].rstrip(b"\0").decode()
        head += size
        offset, length = unpack_from("<QQ", raw, head)
        head += 36
        require(base + offset + length <= table, "Entry past payload")
        rows[key] = raw[base + offset:base + offset + length]
    require(len(rows) == count and head == len(raw), "Unexpected PCK index")
    return rows


def scenes(old, new, key):
    left, right = pck(old.read(key)), pck(new.read(key))
    require(left.keys() == right.keys(), "PCK member drift")
    scripts = [p for p in left if p.endswith(".gdc")]
    require(scripts and all(left[p] == right[p] for p in scripts), "Compiled script drift")
    print(key, len(left), "members", len(scripts), "identical compiled scripts")
    for name in sorted(left):
        a, b = left[name], right[name]
        if a == b:
            continue
        require(name.endswith(".scn") and len(a) == len(b), "Unexpected scene change")
        positions = [i for i in range(len(a)) if a[i] != b[i]]
        require(len(positions) == 4 and b"node_ids" in a[max(0, positions[0] - 28):positions[0]],
                "Unexpected scene delta")
        print(name, "changed offsets near node_ids", positions)


def evidence(arc, name, owner, sums, source):
    if name.startswith("web-") and name != "web-build-evidence":
        log = arc.read("browser.txt").decode()
        require(log.count("PICKER cancel event after verified") == 4
                and log.count("PICKER late") == 4 and "REJECT 3314-byte file" in log,
                "Missing picker or limit evidence")
        records = [json.loads(arc.read(k)) for k in arc.namelist() if k.endswith("result.json")]
        require(len(records) == 2, "Missing viewport")
        for r in records:
            require(r["status"] == "passed" and not r["errors"] and r["requests_during_roundtrip"] == 0
                    and r["pck_sha256"] == sums["Web/index.pck"] and r["wasm_sha256"] == sums["Web/index.wasm"]
                    and r["engine"] == name.split("-")[1], "Unexpected browser evidence")
            print(r["engine"], r["version"], "offline reload ms", r["offline_reload_ms"], "cases", len(r["runs"]))
    elif name == "web-build-evidence":
        for line in arc.read("SHA256SUMS").decode().splitlines():
            checksum, key = line.split()
            require(sums["Web/" + key] == checksum, "Web build mismatch")
    elif name == "exchange-report":
        report = arc.read("report.md").decode()
        require(source in report and report.count("| passed |") == 8 and report.count("| rejected |") == 2,
                "Exchange report mismatch")
        print("Exchange report / 8 passed and 2 rejected")
    elif name == "owner-preview-evidence":
        require(arc.read("owner/SHA256SUMS") == owner.read("SHA256SUMS")
                and arc.read("inbox/builds.json") == owner.read("Guide/builds.json"), "Mixed builds")
        log = arc.read("clipboard-reader.log").decode()
        require(all(k in log for k in [sums["Windows/VDCodePrompt.pck"], "PASS binary confirmed",
                    "PASS empty confirmed", "PASS Paste recovered 00 ff 80 0d 0a 41 00"]), "Clipboard mismatch")
        print("Hosted clipboard log / PCK, binary, empty and paste checked")
    else:
        raise ValueError("Unexpected QA input")


def files(z):
    members = [m for m in z.infolist() if not m.is_dir()]
    require(len(members) == len({m.filename.casefold() for m in members}), "Duplicate names")
    return {m.filename: digest(z.read(m)) for m in members}


def check_guide(html, packages):
    # Fixed templates in the two pinned builds. The script constructs URLs from these attributes.
    require(set(packages) == {"windows", "web"}, "Wrong guide targets")
    require(html.count("data-artifact=") == 2 and html.count("/actions/runs/") == 4
            and html.count("/commit/") == 2, "Unexpected guide link count")
    root = "https://github.com/114qq/VisualData"
    for info in packages.values():
        run = f'href="{root}/actions/runs/{info["run"]}"'
        source = f'href="{root}/commit/{info["source"]}"'
        button = f'{run} data-artifact="{info["id"]}" data-expires="{info["expires"]}"'
        require(html.count(run) == 4 and html.count(source) == 2 and html.count(button) == 1
                and html.count(info["sha256"]) == 1, "Guide mismatch")


def run(baseline, folder, pr="111"):
    pins = json.loads(Path(__file__).with_name("inputs.json").read_bytes())
    pin = pins[pr]
    candidate = folder / "owner.zip"
    require(digest(baseline.read_bytes()) == pins["106"]["owner_sha256"], "Baseline pin")
    require(candidate.stat().st_size == pin["owner_bytes"]
            and digest(candidate.read_bytes()) == pin["owner_sha256"], "Candidate pin")
    with ZipFile(baseline) as old, ZipFile(candidate) as owner:
        print("Owner ZIP bytes", baseline.stat().st_size, candidate.stat().st_size)
        sums = files(owner)
        sums.pop("SHA256SUMS")
        lines = owner.read("SHA256SUMS").decode().splitlines()
        require(len(lines) == len(sums) == pin["indexed_files"]
                and sums == {s[66:]: s[:64] for s in lines}, "Owner checksums")
        print("Verified indexed files", len(sums))
        meta = json.loads(owner.read("SOURCES.json"))
        if pr == "116":
            require(meta["inputs"] == pin["inputs"] and digest(owner.read("SHA256SUMS")) == pin["index_sha256"],
                    "Wrong assembly sources or index")
            print("Assembly inputs", len(pin["inputs"]), "index", pin["index_sha256"])
        require(meta["source"] == pin["source"] and meta["packages"] == json.loads(owner.read("Guide/builds.json")),
                "Owner metadata")
        for target in ("Windows", "Web"):
            key = target.lower()
            info = meta["packages"][key]
            path = folder / (key + ".zip")
            require(info["source"] == pin["source"] and info["bytes"] == path.stat().st_size
                    and info["run"] == pin["run"] and info["id"] == pin[key + "_id"]
                    and info["sha256"] == pin[key + "_sha256"] == digest(path.read_bytes()), "Wrong input")
            with ZipFile(path) as download:
                if target == "Windows":
                    checksum, filename = download.read("SHA256SUMS").decode().strip().split()
                    data = download.read(filename)
                    require(digest(data) == checksum == meta["windows_inner_sha256"], "Inner ZIP")
                    with ZipFile(BytesIO(data)) as nested:
                        payload = files(nested)
                else:
                    payload = files(download)
            require(payload == {k.split("/", 1)[1]: h for k, h in sums.items() if k.startswith(target + "/")},
                    "Mixed payload")
            print(target, len(payload), "files match separate download")
        for page in ("Guide/downloads.html", "Guide/en/downloads.html"):
            check_guide(owner.read(page).decode(), meta["packages"])
            print("Verified run, source, artifact, expiry and hashes", page)
        for key in ("Windows/VDCodePrompt.pck", "Web/index.pck"):
            scenes(old, owner, key)
        for name, info in sorted(pin["evidence"].items()):
            path = folder / (name + ".zip")
            require(path.stat().st_size == info["bytes"] and digest(path.read_bytes()) == info["sha256"], "QA ZIP")
            with ZipFile(path) as arc:
                evidence(arc, name, owner, sums, pin["source"])
            print("Verified", name, info["id"])


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("baseline", type=Path)
    cli.add_argument("folder", type=Path)
    cli.add_argument("--pr", choices=("111", "116"), default="111")
    args = cli.parse_args()
    run(args.baseline, args.folder, args.pr)
