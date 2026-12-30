"""Build a blocked, per-file engineering ledger. Archive identity is not distribution clearance."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
from zipfile import ZipFile

from compare import digest, require

HERE = Path(__file__).resolve().parent
AUDIT = "43f871f46f5ca24e9a2579904fd9575f09f16084710b22fa6b7e105a7dc2b612"
NATIVE = (".exe", ".pyd", ".dll")
OTHER = (".pck", ".wasm", ".js", ".zip", ".lib", ".npy", ".npz", ".bin", ".pkl", ".fits", ".gz", ".png")
PLUGIN = "Windows/codec/_internal/cv2/opencv_videoio_ffmpeg510_64.dll"
GENERATED = "Windows/codec/vdcode-codec.exe"
PYTHON = "Windows/PYTHON-LICENSE.txt"
NP = "Windows/codec/_internal/numpy-2.4.6.dist-info/licenses/LICENSE.txt"
PIL = "Windows/codec/_internal/pillow-13.0.0.dist-info/licenses/LICENSE"
CV = "Windows/codec/_internal/cv2/LICENSE.txt"
CV3 = "Windows/codec/_internal/cv2/LICENSE-3RD-PARTY.txt"


def upstream(audit, folder):
    sources = defaultdict(list)
    for ref in audit["references"]:
        path = folder / ref["file"]
        require(digest(path.read_bytes()) == ref["sha256"], "Wrong input " + path.name)
        with ZipFile(path) as z:
            for member in z.infolist():
                if not member.is_dir():
                    sources[digest(z.read(member))].append((path.name, member.filename))
    return sources


def read(path, pin):
    require(digest(path.read_bytes()) == pin["owner_sha256"], "Wrong owner archive")
    with ZipFile(path) as z:
        meta = json.loads(z.read("SOURCES.json"))
        require(meta["source"] == pin["source"], "Wrong source")
        files = [f for f in z.infolist() if not f.is_dir()]
        require(len(files) == len({f.filename.casefold() for f in files}), "Duplicate member")
        sums = {f.filename: digest(z.read(f)) for f in files if f.filename != "SHA256SUMS"}
        lines = z.read("SHA256SUMS").decode().splitlines()
        require(len(lines) == len(sums) and sums == {s[66:]: s[:64] for s in lines}, "Inventory mismatch")
        return sums


def category(key, item, engines):
    name = Path(key).name.lower()
    if key in engines:
        return "Godot 4.6.3", [key.split("/")[0] + "/GODOT-NOTICES.txt"]
    if key == GENERATED:
        return "PyInstaller 6.22.3 / generated", ["Windows/LICENSE.txt", PYTHON]
    if item.get("category") == "Microsoft signature":
        return "Microsoft UCRT", [PYTHON]
    if key == PLUGIN:
        return "FFmpeg plugin", [CV3]
    if name == "cv2.pyd":
        return "OpenCV 5.1.0.95", [CV, CV3]
    if name.startswith(("vcruntime", "msvcp")):
        return "VC runtime", [NP] if name.startswith("msvcp") else [PYTHON]
    if name.startswith(("libssl-", "libcrypto-")) or name.startswith(("_ssl.", "_hashlib.")):
        return "CPython / OpenSSL", [PYTHON]
    if name.startswith(("libffi-", "_ctypes.")):
        return "CPython / libffi", [PYTHON]
    if name.startswith("libscipy_openblas"):
        return "OpenBLAS / LAPACK / GCC", [NP]
    if "/numpy/" in key:
        return "NumPy 2.4.6", [NP]
    if "/PIL/" in key:
        return "Pillow 13.0.0", [PIL]
    if name.endswith(".pck") or name.startswith("index.service.worker"):
        return "Godot export / project", [key.split("/")[0] + "/GODOT-NOTICES.txt", "LICENSE.txt"]
    if name == "base_library.zip":
        return "Frozen standard library", [PYTHON]
    if key.startswith("Windows/codec/") and name.endswith(NATIVE):
        require(any(x[0].startswith("python-3.11.9-") for x in item.get("matches", [])), "Unmapped " + key)
        return "CPython 3.11.9", [PYTHON]
    require(not name.endswith(NATIVE + (".lib", ".wasm")), "Unknown binary " + key)
    return "Guide / Web / samples", ["LICENSE.txt"]


def check_register(groups, used):
    require(len(groups) == len(used) and used == {g["group"] for g in groups}, "Group coverage")
    required = {"group", "observed_input_and_build", "license_or_notice_to_verify",
                "unresolved_provenance_and_obligation", "required_supplier"}
    require(all(set(g) == required and all((s or "").strip() for s in g.values()) for g in groups),
            "Unowned release blocker")


def build(audit_path, inputs, archives, target):
    pins = json.loads((HERE / "inputs.json").read_bytes())
    require(digest(audit_path.read_bytes()) == AUDIT, "Unpinned audit")
    audit = json.loads(audit_path.read_bytes())
    previous = {r["path"]: r for r in audit["windows_native"]}
    engines = audit["engine_files"]
    require(audit["source"] == pins["106"]["source"], "Unexpected #110 baseline")
    known = upstream(audit, inputs)
    versions = {pr: read(path, pins[pr]) for pr, path in archives.items()}
    original = versions["106"]
    baseline = {p for p in original if p.lower().endswith(NATIVE + OTHER)}
    require({p for p in baseline if p.lower().endswith(NATIVE)} == previous.keys(), "Native coverage")
    for pr, sums in versions.items():
        expected = baseline if pr == "106" else baseline - {PLUGIN}
        require({k for k in sums if k.lower().endswith(NATIVE + OTHER)} == expected, "Unexpected file set")
        for key in expected:
            if key != GENERATED and key.lower().endswith(NATIVE + (".lib", ".wasm")):
                require(sums[key] == original[key], "Unreviewed binary drift " + key)
    rows = []
    notices = {}
    for key in sorted(baseline):
        sha = original[key]
        item = previous.get(key, {})
        if item:
            require(item["sha256"] == sha, "Audit mismatch " + key)
        group, paths = category(key, item, engines)
        for path in paths:
            require(all(s[path] == original[path] for s in versions.values()), "Notice changed " + path)
            notices[path] = original[path]
        source, member = "Generated or project input / see source pins", ""
        if key in engines:
            source, member = "Godot 4.6.3 templates", engines[key]
        elif "signature" in item:
            source = "Microsoft signed " + item["signature"]["version"]
            require(item["signature"]["status"] == "Valid", "Signature reference")
        elif key.startswith("Windows/codec/_internal/") and key.endswith(".lib"):
            member = key.removeprefix("Windows/codec/_internal/")
            matches = [f for f, m in known[sha] if m == member and f.startswith("numpy-2.4.6-")]
            require(len(matches) == 1, "Library provenance " + key)
            source = matches[0]
        elif item.get("matches"):
            source, member = item["matches"][0]
            require((source, member) in known[sha], "Missing archived source " + key)
        elif key.startswith("Windows/codec/_internal/numpy/"):
            member = key.removeprefix("Windows/codec/_internal/")
            matches = [f for f, m in known[sha] if m == member]
            require(len(matches) == 1, "NumPy data provenance " + key)
            source = matches[0]
        row = {"path": key, **{"sha256_" + pr: sums.get(key, "ABSENT") for pr, sums in versions.items()},
               "group": group, "reference": source, "member": member,
               "notice_leads": " | ".join(paths), "status": "BLOCKED"}
        rows.append(row)
    with (HERE / "component-register.csv").open(encoding="utf-8", newline="") as f:
        groups = list(csv.DictReader(f))
    check_register(groups, {row["group"] for row in rows})
    target.mkdir(exist_ok=True)
    with (target / "binary-map.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (target / "notice-hashes.json").write_text(json.dumps(notices, indent=2, sort_keys=True) + "\n",
                                               encoding="utf-8", newline="\n")
    print("Indexed files by build", {key: len(sums) for key, sums in versions.items()})
    print("Mapped rows", len(rows), "blocked", sum(r["status"] == "BLOCKED" for r in rows))
    print("By group", dict(sorted(Counter(r["group"] for r in rows).items())))
    print("NumPy .lib exact wheel members", sum(r["path"].endswith(".lib") for r in rows))
    print("Notice leads", len(notices), "distribution clearance false")


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    for arg in ("audit", "inputs", "baseline", "trimmed", "target"):
        cli.add_argument(arg, type=Path)
    cli.add_argument("--combined", type=Path)
    args = cli.parse_args()
    archives = {"106": args.baseline, "111": args.trimmed}
    if args.combined:
        archives["116"] = args.combined
    build(args.audit, args.inputs, archives, args.target)
