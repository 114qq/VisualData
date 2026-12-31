"""Compare local Windows containers without changing any #116 program bytes."""

import argparse
from copy import copy
import hashlib
import json
from pathlib import Path
import stat
import subprocess
import time
from zipfile import ZIP_DEFLATED, ZipFile

BASE = "3c3cf746f3c5be35d9da205bcfcdcdc7875b183c52ee658fb9a6ec400c85015c"
WEB = "94569d412e6fa6e10b26d078f6dc076dc3bfdf98e914b2c831a2614d88c43942"
OPTIONS = ["-t7z", "-mx=7", "-m0=LZMA2:d=32m", "-ms=64m", "-mmt=2",
           "-mtm=off", "-mtc=off", "-mta=off"]


def check(value, message):
    if not value:
        raise ValueError(message)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def snapshot(root):
    files = {}
    raw = 0
    for path in root.rglob("*"):
        info = path.lstat()
        attrs = getattr(info, "st_file_attributes", 0)
        check(not (path.is_symlink() or attrs & stat.FILE_ATTRIBUTE_REPARSE_POINT), "Link")
        if path.is_dir():
            continue
        check(path.is_file(), "Special file")
        # Ignore archive bit and timestamps. Compare Windows read-only, hidden and system.
        files[path.relative_to(root).as_posix()] = [digest(path), attrs & 7]
        raw += info.st_size
    tree = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
    return dict(files=len(files), raw_bytes=raw, tree_sha256=tree)


def run(exe, *args, cwd=None):
    start = time.perf_counter()
    result = subprocess.run([exe, *args], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    elapsed = round((time.perf_counter() - start) * 1000)
    if result.returncode:
        print(result.stdout.decode(errors="replace")[-1600:])
        result.check_returncode()
    return elapsed


def unpack(seven, path, dest, expected):
    dest.mkdir()
    ms = run(seven, "x", "-bsp0", "-y", "-o" + str(dest), path)
    actual = snapshot(dest)
    check(actual == expected, f"Extraction differs: {dest.name}")
    print("EXTRACT", dest.name, ms, "ms, verified", actual["files"], "files", flush=True)
    return ms


def package(windows, web, out, seven):
    check(digest(windows) == BASE and digest(web) == WEB, "Expected exact #121 ZIPs")
    out.mkdir()
    inputs = out / "source"
    inputs.mkdir()
    with ZipFile(windows) as source:
        source.extractall(inputs)
        entries = source.infolist()
        check(len(entries) == 1324 and all(i.filename.startswith("Windows/") for i in entries),
              "Unexpected pinned files")
        start = time.perf_counter()
        zip9 = out / "windows-9.zip"
        with ZipFile(zip9, "x") as dest:
            for entry in entries:
                dest.writestr(copy(entry), source.read(entry), compress_type=ZIP_DEFLATED,
                              compresslevel=9)
        zip_ms = round(1000 * (time.perf_counter() - start))
        with ZipFile(zip9) as candidate:
            def metadata(info):
                return (info.filename, info.file_size, info.CRC, info.external_attr,
                        info.create_system, info.date_time, info.compress_type)
            check(list(map(metadata, entries)) == list(map(metadata, candidate.infolist())),
                  "ZIP member metadata changed")

    with ZipFile(web) as source:
        source.extractall(out / "web")
    files = snapshot(inputs)
    check((files["files"], files["raw_bytes"]) == (1324, 279176512), "Unexpected baseline")
    print("BASE", files, "ZIP9", zip9.stat().st_size, "bytes", zip_ms, "ms", flush=True)
    solid = out / "windows.7z"
    solid_ms = run(seven, "a", "-bsp0", *OPTIONS, solid, "Windows", cwd=inputs)
    print("7Z", solid.stat().st_size, "bytes", solid_ms, "ms", flush=True)
    archives = {"zip6": windows, "zip9": zip9, "seven": solid}
    result = {"windows": files, "web": snapshot(out / "web"), "web_zip_sha256": WEB,
              "seven_sha256": digest(seven), "seven_options": OPTIONS, "archives": {}}
    for name, path in archives.items():
        entry = {"bytes": path.stat().st_size, "sha256": digest(path),
                 "compress_ms": {"zip9": zip_ms, "seven": solid_ms}.get(name)}
        entry["extract_ms"] = unpack(seven, path, out / name, files)
        result["archives"][name] = entry
        print(name, entry, flush=True)
    check(snapshot(inputs) == files, "Source changed")
    (out / "measure.json").write_bytes((json.dumps(result, indent=2) + "\n").encode())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ("windows", "web", "output", "seven"):
        cli.add_argument(arg, type=Path)
    args = cli.parse_args()
    package(args.windows.resolve(), args.web.resolve(), args.output.resolve(), args.seven.resolve())
