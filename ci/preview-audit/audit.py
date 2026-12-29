"""Check the immutable #106 owner ZIP and report evidence without granting clearance."""
import argparse
from collections import Counter
from io import BytesIO
import json
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile

from engines import measure
from references import REFS, ROOT, TEMPLATES, check, sha, templates, verified, verify

SOURCE = "8eb563ed7c25863f60308fb816634cf9015d2405"
ARCHIVE = "d651256f9d994fae11bc4a15c3ffebb37da55177f0dadf807789b63d987f6760"
GODOT = "7d41c59c457bd5a245092b4e7eb2d833e3b3f8c3"
NATIVE = (".dll", ".pyd", ".exe")
MS_SIGNER = "CN=Microsoft Corporation, O=Microsoft Corporation, L=Redmond, S=Washington, C=US"


def verify_owner(z):
    entries = [i.filename for i in z.infolist() if not i.is_dir()]
    check(len(entries) == len(set(entries)), "Duplicate ZIP entry")
    lines = [line.split("  ", 1) for line in z.read("SHA256SUMS").decode().splitlines()]
    sums = {name: digest for digest, name in lines}
    check(len(sums) == len(lines) == 1382, "Incorrect or duplicate checksums")
    check(set(entries) == set(sums) | {"SHA256SUMS"}, "Unlisted or absent ZIP entry")
    for name, digest in sums.items():
        check(sha(z.read(name)) == digest, f"Wrong bytes: {name}")
    check(json.loads(z.read("SOURCES.json"))["source"] == SOURCE, "Wrong package source")
    for target in ("Windows", "Web"):
        key = target + "/INVENTORY.json"
        report = json.loads(z.read(key))
        check(report["source"] == SOURCE and report["target"] == target, key)
        check(report["files"] == {s.split("/", 1)[1]: h for s, h in sums.items()
                                  if s.startswith(target + "/") and s != key}, key)
    return sums


def verify_engines(sums, files, measurements):
    matched = {}
    for key, original in zip(("VDCodePrompt.exe", "VDCodePrompt.console.exe"), TEMPLATES[:2]):
        check(sums["Windows/" + key] == sha(files[original]), f"Different template: {key}")
        matched["Windows/" + key] = original
    with ZipFile(BytesIO(files[TEMPLATES[2]])) as z:
        for suffix in (".js", ".wasm", ".audio.worklet.js", ".audio.position.worklet.js"):
            key = "Web/index" + suffix
            check(sums[key] == sha(z.read("godot" + suffix)), f"Different template: {key}")
            matched[key] = TEMPLATES[2] + "/godot" + suffix
    for platform in ("Windows", "Web"):
        data = measurements[platform]
        check(data["os"] == platform and data["release"] and data["template"], "Wrong runtime")
        check(data["revision"] == GODOT, "Unexpected Godot revision")
        check(data["sha256"] == sums[platform + "/GODOT-NOTICES.txt"], "Different runtime notices")
    return matched


def signature_records(names, read):
    with tempfile.TemporaryDirectory(prefix="vd105-ucrt-") as temp:
        for path in names:
            (Path(temp) / Path(path).name).write_bytes(read(path))
        result = subprocess.check_output(["pwsh.exe", "-NoProfile", "-NonInteractive", "-File",
                                          ROOT / "signatures.ps1", "-Directory", temp], timeout=150)
    return json.loads(result)


def verify_signatures(items, sums):
    by_path = {"Windows/codec/_internal/" + row["file"]: row for row in items}
    check(len(items) == len(by_path) == 44 and set(by_path) == set(sums), "UCRT file coverage")
    for name, row in by_path.items():
        check(row["sha256"] == sums[name], "Signed bytes differ")
        check(row["status"] == "Valid" and row["signer"] == MS_SIGNER, "Unverified publisher")
    return by_path


def upstream_index(folder):
    index = {}
    for package in REFS["packages"]:
        with ZipFile(verified(folder, package)) as archive:
            for entry in archive.infolist():
                key = entry.filename
                if key.lower().endswith(NATIVE) or is_notice(key):
                    # Duplicate texts can occur in a wheel. Preserve every matching path.
                    index.setdefault(sha(archive.read(entry)), []).append([package["file"], key])
    return index


def is_notice(key):
    return any(word in Path(key).name.lower() for word in ("license", "copyright", "copying", "notice"))


def inventory(sums, inputs, matched, read):
    binaries = {k: h for k, h in sums.items() if k.startswith("Windows/") and k.lower().endswith(NATIVE)}
    ucrt = {k: h for k, h in binaries.items() if k.startswith("Windows/codec/_internal/api-ms-win-")
            or k == "Windows/codec/_internal/ucrtbase.dll"}
    signatures = verify_signatures(signature_records(ucrt, read), ucrt)
    index = upstream_index(inputs)
    rows = []
    for path, digest in sorted(binaries.items()):
        row = dict(path=path, sha256=digest)
        if path in matched:
            row.update(category="template", member=matched[path])
        elif path in signatures:
            row.update(category="Microsoft signature", signature=signatures[path])
        elif digest in index:
            row.update(category="archive match", matches=index[digest])
        else:
            check(path == "Windows/codec/vdcode-codec.exe", f"Unmapped binary: {path}")
            row.update(category="generated launcher / unresolved")
        rows.append(row)
    notices = {path: index[digest] for path, digest in sums.items() if path.startswith("Windows/")
               and (path == "Windows/PYTHON-LICENSE.txt" or
                    (path.startswith("Windows/codec/") and is_notice(path))) and digest in index}
    check(len(notices) == 27, "Dependency license coverage changed")
    return rows, notices


def audit(owner, inputs, output, godot, installed, chrome):
    verify(owner, ARCHIVE, 359508875)
    with ZipFile(owner) as z:
        sums = verify_owner(z)
        print("Verified owner ZIP and all", len(sums), "SHA256SUMS entries", flush=True)
        files = templates(inputs, installed)
        results = measure(godot, chrome, z.read)
        matched = verify_engines(sums, files, results)
        print("Verified release template files and runtime notices", results, flush=True)
        binaries, notices = inventory(sums, inputs, matched, z.read)
    counts = Counter(row["category"] for row in binaries)
    report = dict(source=SOURCE, owner_zip_sha256=ARCHIVE, distribution_clearance=False,
                  references=REFS["packages"],
                  template_origin="local comparison only" if installed else REFS["templates"],
                  template_inputs={name: sha(data) for name, data in files.items()},
                  engine_files=matched, runtime=results, windows_native_counts=counts,
                  windows_native=binaries, windows_dependency_notices=notices)
    output.mkdir(parents=True, exist_ok=False)
    path = output / "runtime-evidence.json"
    path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf8", newline="\n")
    print("Windows native files", len(binaries), dict(counts), "notice file matches", len(notices))
    print("Preview only. Distribution review still open.")
    print(path.name, sha(path.read_bytes()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("owner", "inputs", "output"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--godot", type=Path, required=True, help="Trusted Godot 4.6.3 console executable")
    parser.add_argument("--installed", type=Path, help="Compare to installed templates only")
    parser.add_argument("--chrome", action="store_true", help="Use installed Chrome")
    args = parser.parse_args()
    args.godot = args.godot.resolve(strict=True)
    audit(**vars(args))
