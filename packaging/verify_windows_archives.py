"""Compare the three study ZIPs with the Windows build inventory before upload."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from zipfile import BadZipFile, ZipFile

CODEC = "vdcode-codec"
DESKTOP = "VDCodePrompt-Python"
PACKAGES = {
    "vdcode-codec-windows-x64.zip": (CODEC,),
    "VDCodePrompt-Python-windows-x64.zip": (DESKTOP,),
    "VDCode-Windows-Combined.zip": (CODEC, DESKTOP),
}


def digest(stream):
    checksum = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        checksum.update(chunk)
    return checksum.hexdigest()


def index_rows(rows, key, required):
    indexed = {row[key]: row for row in rows}
    if len(indexed) != len(rows) or indexed.keys() != set(required):
        raise ValueError(f"missing, unexpected or repeated {key} in inventory")
    return indexed


def inventory(row):
    files = {f["path"]: (f["bytes"], f["sha256"]) for f in row["files"]}
    if not files or len({p.casefold() for p in files}) != len(row["files"]):
        raise ValueError(f"empty or duplicate file inventory in {row['name']}")
    if sum(size for size, _ in files.values()) != row["unpacked_bytes"]:
        raise ValueError(f"incorrect unpacked size for {row['name']}")
    return files


def verify_zip(path, record, expected):
    with path.open("rb") as stream:
        if path.stat().st_size != record["bytes"] or digest(stream) != record["sha256"]:
            raise ValueError(f"archive size or SHA-256 mismatch for {path.name}")
        pending = expected.copy()
        with ZipFile(stream) as archive:
            for member in archive.infolist():
                name = member.filename.replace("\\", "/")
                if member.is_dir() and member.file_size == 0:
                    continue
                if name not in pending:
                    raise ValueError(f"{path.name} unexpected or repeated file {name!r}")
                size, sha = pending.pop(name)
                with archive.open(member) as content:
                    if member.file_size != size or digest(content) != sha:
                        raise ValueError(f"{path.name} content mismatch for {name!r}")
        if pending:
            raise ValueError(f"{path.name} missing {min(pending)!r} ({len(pending)} missing)")


def report(manifest, commit):
    data = json.loads(manifest.read_bytes())
    if not re.fullmatch("[0-9a-f]{40}", commit) or data["commit"] != commit:
        raise ValueError("unexpected source commit")
    variants = index_rows(data["variants"], "name", [CODEC, DESKTOP])
    archives = index_rows(data["archives"], "path", PACKAGES)
    files = {name: inventory(row) for name, row in variants.items()}
    lines = [
        "## Windows x64 packaging study",
        "",
        f"Source {commit}",
        "",
        "| Archive | ZIP bytes | ZIP MiB | Unpacked bytes | Unpacked MiB | Files |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for filename, folders in PACKAGES.items():
        expected = {f"{root}/{path}": entry for root in folders for path, entry in files[root].items()}
        record = archives[filename]
        verify_zip(manifest.parent / filename, record, expected)
        packed = record["bytes"]
        unpacked = sum(variants[root]["unpacked_bytes"] for root in folders)
        lines.append(f"| {filename} | {packed:,} | {packed / 2**20:.2f} | "
                     f"{unpacked:,} | {unpacked / 2**20:.2f} | {len(expected):,} |")

    overlap = [size for path, (size, sha) in files[CODEC].items()
               if files[DESKTOP].get(path) == (size, sha)]
    lines += [
        "",
        "All three ZIPs and their file contents matched BUILD-MANIFEST.json.",
        "The combined ZIP contains both standalone tools. The Actions artifact bundles "
        "all three ZIPs and build records. The Godot owner preview is separate.",
        "",
        f"Both tools contain {len(overlap):,} identical files at matching relative paths "
        f"({sum(overlap):,} logical bytes per copy). ZIP savings would require a separate measurement.",
    ]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--summary", type=Path)
    args = parser.parse_args()
    try:
        text = report(args.manifest, args.commit)
    except (OSError, BadZipFile, KeyError, ValueError) as exc:
        parser.error(str(exc))
    print(text, end="")
    if args.summary:
        with args.summary.open("a", encoding="utf-8", newline="\n") as summary:
            summary.write(text)


if __name__ == "__main__":
    main()
