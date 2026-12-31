"""Observe only the direct #116 processes started by this local Windows test."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import statistics
import subprocess
import sys
import time

import psutil

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "package-105"))
from accept import WIN_TREE
from containers import check, snapshot

MARKER = "VDCodePrompt.exe"
CODEC = "codec/vdcode-codec.exe"
PAYLOAD = b"\x00\xff\x80\r\nA\x00"
ORDER = (("plain", "ntfs"), ("ntfs", "plain")) * 3


def validate(root, compressed):
    record = snapshot(root)
    check(record["tree_sha256"] == WIN_TREE, "Unrecognized Windows content")
    count = 0
    for f in root.rglob("*"):
        if f.is_file():
            s = f.stat()
            actual = bool(s.st_file_attributes & stat.FILE_ATTRIBUTE_COMPRESSED)
            check(actual == (compressed and s.st_size >= 1048576), "Unexpected compression flags")
            count += int(actual)
    check(count == (13 if compressed else 0), "Unexpected cohort")
    return record


def run_child(cmd, work, root, observe):
    # Separate instrumented runs from all timing samples.
    seen = set()
    n = 0
    start = time.perf_counter()
    with subprocess.Popen(cmd, cwd=work, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as child:
        try:
            if observe:
                try:
                    process = psutil.Process(child.pid)
                    while child.poll() is None and time.perf_counter() - start < 45:
                        for entry in process.memory_maps():
                            path = Path(entry.path)
                            if path.is_relative_to(root):
                                seen.add(path.relative_to(root).as_posix())
                        n += 1
                        time.sleep(0.02)
                except psutil.NoSuchProcess:
                    pass
            stdout, stderr = child.communicate(timeout=60)
            ms = round(1000 * (time.perf_counter() - start), 1)
        except BaseException:
            if child.poll() is None:
                child.kill()
            child.communicate()
            raise
    result = {"exit": child.returncode}
    if observe:
        result.update(samples=n, mapped=sorted(seen))
    else:
        result["ms"] = ms
    return result, stdout, stderr


def trial(folder, work, observe):
    root = folder / "Windows"
    work.mkdir()
    data = work / "sample.bin"
    data.write_bytes(PAYLOAD)
    large = work / "too-large.bin"
    large.write_bytes(b"x" * 3314)
    preview = work / "card.png"
    recovered = work / "recovered.bin"
    codec = root / CODEC
    commands = {
        "start": [root / MARKER, "--headless", "--quit-after", "8"],
        "encode": [codec, "encode", "--input", data, "--output", preview],
        "decode": [codec, "decode", "--image", preview, "--output", recovered],
        "save_png": [codec, "save-png", "--input", preview, "--output", work / "copy.png"],
        "save_bytes": [codec, "save-bytes", "--input", recovered, "--output", work / "copy.bin"],
        "reject": [codec, "encode", "--input", large, "--output", work / "refused.png"],
    }
    records = {}
    for name, cmd in commands.items():
        result, stdout, stderr = run_child(cmd, work, root, observe)
        records[name] = result
        if name == "reject":
            check(result["exit"] == 1 and not stdout and not (work / "refused.png").exists(),
                  "Expected oversized rejection")
            reply = json.loads(stderr)
            check(reply["status"] == "failure" and "3313" in reply["reason"], "Wrong failure")
        else:
            check(result["exit"] == 0 and not stderr, "Unexpected exit or diagnostic in " + name)
            if name == "start":
                check(b"Godot Engine v4.6.3" in stdout, "Engine identity")
            else:
                reply = json.loads(stdout)
                check(reply["status"] == "verified" and reply["operation"] == cmd[1], "Wrong operation")
        if observe:
            required = MARKER if name == "start" else CODEC
            check(required in result["mapped"], "Did not sample the selected executable")
    check(recovered.read_bytes() == (work / "copy.bin").read_bytes() == PAYLOAD, "Payload changed")
    png = preview.read_bytes()
    check(png.startswith(b"\x89PNG\r\n\x1a\n") and png == (work / "copy.png").read_bytes(), "PNG changed")
    return {"runs": records, "png_sha256": hashlib.sha256(png).hexdigest(),
            "payload_sha256": hashlib.sha256(recovered.read_bytes()).hexdigest()}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("plain", "ntfs", "out"):
        cli.add_argument(name, type=Path)
    args = cli.parse_args()
    check(os.name == "nt" and args.plain.resolve().drive == args.ntfs.resolve().drive, "Same Windows volume required")
    roots = {"plain": args.plain.resolve(), "ntfs": args.ntfs.resolve()}
    args.out.mkdir()
    evidence = {"order": ORDER, "profiles": {}, "trials": [], "medians_ms": {}}
    for name, root in roots.items():
        record = validate(root, name == "ntfs")
        print("Verified", name, record, flush=True)
        profile = trial(root, args.out / ("map-" + name), True)
        evidence["profiles"][name] = profile
        print(name, "samples", {k: v["samples"] for k, v in profile["runs"].items()}, flush=True)
    for i, pair in enumerate(ORDER):
        for name in pair:
            row = trial(roots[name], args.out / f"{i}-{name}", False)
            evidence["trials"].append(dict(row, pair=i, volume=name))
            print(i, name, {k: v["ms"] for k, v in row["runs"].items()}, flush=True)
    for name, root in roots.items():
        validate(root, name == "ntfs")
        samples = [t["runs"] for t in evidence["trials"] if t["volume"] == name]
        evidence["medians_ms"][name] = {
            k: round(statistics.median(r[k]["ms"] for r in samples), 2) for k in samples[0]}
        print("Median", name, evidence["medians_ms"][name])
    all_runs = [*evidence["profiles"].values(), *evidence["trials"]]
    check(len({r["png_sha256"] for r in all_runs}) == 1, "PNG output drift")
    (args.out / "timing.json").write_bytes((json.dumps(evidence, indent=2) + "\n").encode())
    print("PASS verified output, refusals and unchanged inputs")


if __name__ == "__main__":
    main()
