"""#105 Inventory and repackage only the pinned #116 archive, with no changes to any file."""
from argparse import ArgumentParser
from collections import Counter
from copy import copy
import csv
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED

PIN = "319c86f7696de0c695c8e9de9f388e8793f0b0b135a76b5c2f608b785addae6d"
WEB_FILES = {"Start-Web.cmd", "serve.py", "preview.py", "LICENSE.txt"}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    h = sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def group(path):
    return path.split("/", 1)[0] if "/" in path else "root"


def select(kind, path):
    if kind == "windows":
        return path.startswith("Windows/")
    if kind == "web":
        return path.startswith(("Web/", "Guide/")) or path in WEB_FILES
    check(kind == "owner", "Unknown ZIP")
    return True


def run(source, out):
    check(source.stat().st_size == 318342138 and digest(source) == PIN, "Wrong owner ZIP")
    out.mkdir()
    summary = dict(source_sha256=PIN, source_bytes=source.stat().st_size, groups={}, candidates={})
    with ZipFile(source) as root:
        members = root.infolist()
        check(len(members) == len(set(m.filename.casefold() for m in members)) == 1384, "Entry drift")
        check(all(m.compress_type == ZIP_STORED and not m.is_dir() for m in members), "Not the stored build")
        expected = {s[66:]: s[:64] for s in root.read("SHA256SUMS").decode().splitlines()}
        check(len(expected) == 1383, "Index size")
        expected["SHA256SUMS"] = sha256(root.read("SHA256SUMS")).hexdigest()
        rows = {}
        for m in members:
            name = m.filename
            check(not name.startswith("/") and not set(name.split("/")) & {"..", ".", ""}
                  and ":" not in name and "\\" not in name, "Unexpected path")
            check(sha256(root.read(m)).hexdigest() == expected[name], "Source file mismatch")
            rows[name] = dict(path=name, group=group(name), raw=m.file_size, stored=m.compress_size,
                              sha256=expected[name], unix_mode=oct(m.external_attr >> 16))
        for kind in ("owner", "windows", "web"):
            chosen = [m for m in members if select(kind, m.filename)]
            archive = out / (kind + ".zip")
            with ZipFile(archive, "x") as target:
                for m in chosen:
                    target.writestr(copy(m), root.read(m), compress_type=ZIP_DEFLATED, compresslevel=6)
            dest = out / kind
            with ZipFile(archive) as candidate:
                check(candidate.namelist() == [m.filename for m in chosen], "Wrong members or order")
                for before, after in zip(chosen, candidate.infolist()):
                    check(after.compress_type == ZIP_DEFLATED
                          and (before.external_attr, before.create_system, before.date_time) ==
                          (after.external_attr, after.create_system, after.date_time), "ZIP metadata changed")
                    if kind == "owner":
                        rows[before.filename]["deflate6"] = after.compress_size
                    else:
                        check(after.compress_size == rows[before.filename]["deflate6"], "Unexpected size")
                candidate.extractall(dest)
            actual = {p.relative_to(dest).as_posix(): digest(p) for p in dest.rglob("*") if p.is_file()}
            check(actual == {m.filename: expected[m.filename] for m in chosen}, "Extraction mismatch")
            info = dict(entries=len(chosen), raw=sum(m.file_size for m in chosen),
                        zip_bytes=archive.stat().st_size, sha256=digest(archive))
            summary["candidates"][kind] = info
            print("Verified", kind, info, flush=True)
        for label in sorted({r["group"] for r in rows.values()}):
            selected = [r for r in rows.values() if r["group"] == label]
            summary["groups"][label] = dict(entries=len(selected),
                                          **{k:sum(r[k] for r in selected) for k in ("raw","stored","deflate6")})
        summary["source_entries"] = dict(Counter(m.compress_type for m in members))
        with (out / "files.csv").open("x", newline="", encoding="utf8") as f:
            writer = csv.DictWriter(f, fieldnames=next(iter(rows.values())).keys(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(sorted(rows.values(), key=lambda r: (-r["raw"],r["path"])))
        (out / "summary.json").write_bytes((json.dumps(summary, indent=2) + "\n").encode())


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("out", type=Path)
    run(**vars(cli.parse_args()))
