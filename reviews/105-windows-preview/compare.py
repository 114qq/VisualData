"""Read-only comparison of the two hosted Windows archives. Input ZIPs are pinned in inputs.json."""
from argparse import ArgumentParser
import csv
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
PLUGIN = "codec/_internal/cv2/opencv_videoio_ffmpeg510_64.dll"
STDLIB = "codec/_internal/base_library.zip"


def require(ok, what):
    if not ok:
        raise ValueError(what)


def digest(data):
    return sha256(data).hexdigest()


def entries(archive):
    files = [s for s in archive.infolist() if not s.is_dir()]
    require(len({s.filename.casefold() for s in files}) == len(files), "Duplicate paths")
    return {s.filename: dict(bytes=s.file_size, sha256=digest(archive.read(s))) for s in files}


RECORD = "codec/_internal/numpy-2.4.6.dist-info/RECORD"
SCRIPTS = {"../../Scripts/f2py.exe", "../../Scripts/numpy-config.exe"}


def check_metadata(a, b):
    require(len(a) == len(b) and [r[0] for r in a] == [r[0] for r in b], "RECORD paths differ")
    require(len({r[0] for r in a}) == len(a), "Duplicate RECORD path")
    delta = {}
    for before, after in zip(a, b):
        if before == after:
            continue
        path, old, size = before
        require(path in SCRIPTS and after[2:] == [size] and len(after) == 3, "Unexpected RECORD edit")
        require(all(x.startswith("sha256=") and len(x) == 50 for x in (old, after[1])), "Bad digest")
        delta[path] = dict(digests=[old, after[1]], bytes=int(size))
    require(delta.keys() == SCRIPTS, "Unexpected script set")
    return delta


def one(path, pin):
    contents = path.read_bytes()
    require(digest(contents) == pin["windows_sha256"], "Wrong Actions ZIP")
    with ZipFile(BytesIO(contents)) as outer:
        require(outer.read("SOURCE_COMMIT.txt").decode().strip() == pin["source"], "Wrong source")
        sha, name = outer.read("SHA256SUMS").decode().strip().split()
        require(name == f"VisualData-0.1-{pin['source'][:12]}-windows-x64.zip", "Unexpected ZIP name")
        data = outer.read(name)
        require(digest(data) == sha, "Inner ZIP checksum mismatch")
    with ZipFile(BytesIO(data)) as z:
        rows = entries(z)
        inv = json.loads(z.read("INVENTORY.json"))
        require(inv["target"] == "Windows" and inv["source"] == pin["source"], "Wrong inventory")
        require(inv["files"] == {p: v["sha256"] for p, v in rows.items() if p != "INVENTORY.json"},
                "Inventory mismatch")
        require(z.read("SOURCE_COMMIT.txt").decode().strip() == pin["source"], "Wrong inner source")
        require(not {Path(s).name.casefold() for s in SCRIPTS}.intersection(
            Path(p).name.casefold() for p in rows), "Unexpected shipped NumPy script")
        record = list(csv.reader(z.read(RECORD).decode("utf8").splitlines()))
        with ZipFile(BytesIO(z.read(STDLIB))) as library:
            stdlib = entries(library)
        details = dict(source=pin["source"], artifact=pin["windows_id"],
                       download_bytes=len(contents), download_sha256=digest(contents),
                       windows_zip_bytes=len(data), windows_zip_sha256=sha,
                       files=len(rows), uncompressed_bytes=sum(r["bytes"] for r in rows.values()),
                       inventory_sha256=rows["INVENTORY.json"]["sha256"],
                       video_compressed_bytes=z.getinfo(PLUGIN).compress_size if PLUGIN in rows else 0,
                       environment=z.read("BUILD-ENVIRONMENT.txt").decode().splitlines()[1:],
                       notice_files=sorted(p for p in rows if any(k in Path(p).name.lower()
                                           for k in ("license", "notice", "copying", "copyright"))))
    return details, rows, stdlib, record


def compare(baseline, candidate, pr="111"):
    refs = json.loads((HERE / "inputs.json").read_bytes())
    orig, left, lib1, rec1 = one(baseline, refs["106"])
    slim, right, lib2, rec2 = one(candidate, refs[pr])
    removed = left.keys() - right.keys()
    added = right.keys() - left.keys()
    require(removed == {PLUGIN} and not added, "Unexpected membership change")
    require(left[PLUGIN]["sha256"] == "939bb62c07dd6884fef14d31bd423aee1be8f6a08cac599593b73540b8e3c326",
            "Unexpected plugin revision")
    require(lib1 == lib2, "Python library differs")
    changed = {k: [left[k], right[k]] for k in sorted(left.keys() & right.keys()) if left[k] != right[k]}
    scripts = check_metadata(rec1, rec2)
    require(orig["environment"] == slim["environment"], "Build environment differs")
    allowed = {STDLIB, RECORD, "codec/vdcode-codec.exe", "VDCodePrompt.pck", "SOURCE_COMMIT.txt",
               "INVENTORY.json", "DISTRIBUTION.txt", "BUILD-ENVIRONMENT.txt"}
    require(changed.keys() <= allowed, f"Dependency drift: {changed.keys() - allowed}")
    require(orig["notice_files"] == slim["notice_files"], "Notice paths differ")
    require(not set(orig["notice_files"]).intersection(changed), "Notice contents differ")
    diff = {k: orig[k] - slim[k] for k in ("files", "uncompressed_bytes", "download_bytes", "windows_zip_bytes")}
    return dict(baseline=orig, candidate=slim, reduction=diff,
                numpy_unshipped_script_records=scripts, removed={PLUGIN: left[PLUGIN]}, added={}, changed=changed,
                byte_identical_files=len(right) - len(changed), identical_stdlib_members=len(lib1))


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    for arg in ("baseline", "candidate", "out"):
        cli.add_argument(arg, type=Path)
    cli.add_argument("--pr", choices=("111", "116"), default="111")
    args = cli.parse_args()
    result = compare(args.baseline, args.candidate, args.pr)
    args.out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf8", newline="\n")
    print(result["reduction"])
    print("Changed paths", sorted(result["changed"]))
    print("Identical files", result["byte_identical_files"], "stdlib members", result["identical_stdlib_members"])
