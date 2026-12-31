"""Compare a split ZIP with the measured #121 baseline. Read only ZIP metadata."""

import argparse
import csv
import json
from pathlib import Path
import sys
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "size-116"))
from split import check, select

BASE = Path(__file__).resolve().parents[1] / "size-116" / "evidence"


def baseline(platform):
    source = json.loads((BASE / "summary.json").read_bytes())["candidates"][platform]
    with (BASE / "files.csv").open(encoding="utf-8", newline="") as table:
        files = {row["path"]: (int(row["raw"]), int(row["deflate6"]))
                 for row in csv.DictReader(table) if select(platform, row["path"])}
    check(len(files) == source["entries"] and sum(n for n, _ in files.values()) == source["raw"],
          "Inconsistent baseline")
    return source["zip_bytes"], files


def measure(path, platform):
    files = {}
    seen = set()
    with ZipFile(path) as z:
        for info in z.infolist():
            name = info.filename
            check("\\" not in name and ":" not in name and
                  not {"", ".", ".."}.intersection(name.rstrip("/").split("/")), "Invalid member name")
            if info.is_dir():
                continue
            check(select(platform, name), "Unexpected platform or combined archive")
            check(name.casefold() not in seen, "Duplicate or case collision")
            seen.add(name.casefold())
            files[name] = (info.file_size, info.compress_size)
    check(files, "Empty archive")
    return path.stat().st_size, files


def compare(reference, candidate):
    before, old = reference
    after, new = candidate
    raw_old = sum(n for n, _ in old.values())
    raw_new = sum(n for n, _ in new.values())
    changes = []
    for name in sorted(old.keys() | new.keys()):
        a, b = old.get(name, (0, 0))
        c, d = new.get(name, (0, 0))
        if c > a or d > b:
            changes.append({"path": name, "raw_delta": c - a, "compressed_delta": d - b})
    return {
        "files": len(new), "download_bytes": after, "download_delta": after - before,
        "unpacked_bytes": raw_new, "unpacked_delta": raw_new - raw_old,
        "added": sorted(new.keys() - old.keys()), "missing": sorted(old.keys() - new.keys()),
        "largest_raw_increases": sorted((r for r in changes if r["raw_delta"] > 0),
                                        key=lambda r: -r["raw_delta"])[:10],
        "largest_compressed_increases": sorted((r for r in changes if r["compressed_delta"] > 0),
                                               key=lambda r: -r["compressed_delta"])[:10],
        "review": after > before or raw_new > raw_old or new.keys() != old.keys(),
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("platform", choices=["windows", "web"])
    cli.add_argument("zip", type=Path)
    cli.add_argument("--strict", action="store_true",
                     help="Exit 1 on larger totals or any change to the file list")
    args = cli.parse_args()
    result = compare(baseline(args.platform), measure(args.zip, args.platform))
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return int(args.strict and result["review"])


if __name__ == "__main__":
    sys.exit(main())
