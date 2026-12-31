"""Build a conventional Windows ZIP from the exact #121 split, outside the product tree."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "package-105"))
from accept import WIN_TREE
from containers import BASE, check, digest, run, snapshot

EXE = "4cd7d776c686427226a151789d2d61f0b2ed2c392148cc4e69c0238362fafecf"
DLL = "5bd20fb38499d95c39594f41d4781b6181b3304b7f1f4d06b0182f514e7eaa74"


def file_digest(archive, entry):
    h = hashlib.sha256()
    with archive.open(entry) as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.digest()


def compare_files(before, after):
    """The reference is pinned. Check every output member before using the archive."""
    old = {entry.filename: entry for entry in before.infolist()}
    check(len(after.infolist()) == len(old) and set(after.namelist()) == set(old), "File list changed")
    methods = {"store": 0, "deflate": 0}
    changes = []
    for b in after.infolist():
        a = old[b.filename]
        check(b.compress_type in (ZIP_STORED, ZIP_DEFLATED) and not b.flag_bits & 1,
              f"Unsupported ZIP entry {b.filename}")
        check(b.orig_filename == a.orig_filename and b.file_size == a.file_size
              and (b.external_attr & 7) == (a.external_attr & 7) and b.date_time == a.date_time,
              f"Metadata changed for {b.filename}")
        check(file_digest(before, a) == file_digest(after, b), f"Content changed for {b.filename}")
        methods["store" if b.compress_type == ZIP_STORED else "deflate"] += 1
        changes.append(dict(path=b.filename, baseline=a.compress_size, candidate=b.compress_size,
                            saved=a.compress_size - b.compress_size))
    by_size = sorted(changes, key=lambda entry: -entry["baseline"])
    return dict(files=len(changes), methods=methods, largest_original_members=by_size[:8],
                compressed_data_saved=sum(item["saved"] for item in changes),
                member_order_preserved=before.namelist() == after.namelist(),
                producer_changes=sum(old[b.filename].create_system != b.create_system for b in after.infolist()),
                attribute_changes=sum(old[b.filename].external_attr != b.external_attr for b in after.infolist()))


def build(source, out, seven, level):
    options = ["-tzip", "-mm=Deflate", f"-mx={level}", "-mmt=4", "-mtp=2", "-scsUTF-8"]
    check(digest(source) == BASE, "Expected the exact #121 Windows split")
    check(digest(seven) == EXE and digest(seven.with_name("7z.dll")) == DLL, "Unexpected local 7-Zip")
    out.mkdir()
    tree = out / "source"
    tree.mkdir()
    run(seven, "x", "-y", "-bsp0", "-o" + str(tree), source)
    baseline = snapshot(tree)
    check(baseline["tree_sha256"] == WIN_TREE, "Unexpected extracted source")
    listing = out / "input.txt"
    with ZipFile(source) as original:
        names = sorted(original.namelist())
    listing.write_bytes(("\n".join(names) + "\n").encode("utf-8"))
    candidate = out / "deflate.zip"
    elapsed = run(seven, "a", "-bsp0", *options, candidate, "@" + str(listing), cwd=tree)
    with ZipFile(source) as original, ZipFile(candidate) as packed:
        report = compare_files(original, packed)
    check(snapshot(tree) == baseline, "Input tree changed")
    saved = source.stat().st_size - candidate.stat().st_size
    report.update(source_sha256=BASE, source_bytes=source.stat().st_size,
                  candidate_sha256=digest(candidate), candidate_bytes=candidate.stat().st_size,
                  saved=saved, structure_bytes_saved=saved - report["compressed_data_saved"],
                  input_tree=baseline, command_ms=elapsed, options=options, seven_exe=EXE, seven_dll=DLL)
    (out / "report.json").write_bytes((json.dumps(report, indent=2) + "\n").encode("utf-8"))
    print("PASS", report["files"], "files", report["candidate_bytes"], "bytes",
          saved, "saved", elapsed, "ms", report["candidate_sha256"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("source", "output", "seven"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--level", type=int, choices=(5, 7, 9), default=9)
    args = parser.parse_args()
    build(args.source.resolve(), args.output.resolve(), args.seven.resolve(), args.level)
