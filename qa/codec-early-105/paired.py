"""Compare locally built copies of the same Windows PyInstaller specification."""

import argparse
import hashlib
import json
from pathlib import Path
from statistics import median
import subprocess
import time
from zipfile import ZipFile

import psutil

EXE = "vdcode-codec.exe"
LIB = "_internal/base_library.zip"
PAIRS = (("base", "candidate"), ("candidate", "base")) * 3
CASES = ("oversize", "exists", "missing", "valid")


def check(value, message):
    if not value:
        raise AssertionError(message)


def inventory(folder):
    return {f.relative_to(folder).as_posix(): (f.stat().st_size, hashlib.sha256(f.read_bytes()).hexdigest())
            for f in folder.rglob("*") if f.is_file()}


def contents(path):
    with ZipFile(path) as archive:
        check(len(set(archive.namelist())) == len(archive.namelist()), "Duplicate library entry")
        return {key: hashlib.sha256(archive.read(key)).hexdigest() for key in archive.namelist()}


def test(exe, case, work, label, observe=False):
    src = work / (case + ".bin")
    target = work / (label + "-" + case + ".png")
    if case == "exists":
        target.write_bytes(b"original")
    cmd = [exe, "encode", "--input", src, "--output", target]
    seen = set()
    start = time.perf_counter()
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=work) as job:
        try:
            if observe:
                try:
                    process = psutil.Process(job.pid)
                    while job.poll() is None and time.perf_counter() - start < 30:
                        seen.update(Path(m.path).name for m in process.memory_maps()
                                    if Path(m.path).is_relative_to(exe.parent))
                        time.sleep(0.015)
                except psutil.NoSuchProcess:
                    pass
            out, err = job.communicate(timeout=45)
            ms = round(1000 * (time.perf_counter() - start), 1)
        except BaseException:
            if job.poll() is None:
                job.kill()
            job.communicate()
            raise
    if case == "valid":
        check(job.returncode == 0 and not err, "Valid encode failed")
        msg = json.loads(out)
        check(msg["status"] == "verified" and msg["input_bytes"] == 3313, "Boundary reply")
        check(msg["verified_sha256"] == hashlib.sha256(src.read_bytes()).hexdigest(), "Payload mismatch")
        check(msg["output_sha256"] == hashlib.sha256(target.read_bytes()).hexdigest(), "Preview mismatch")
    else:
        check(job.returncode == 1 and not out and len(err.splitlines()) == 1, "Invalid error channel")
        msg = json.loads(err)
        check(msg["status"] == "failure", "Bad refusal")
        if case == "exists":
            check(target.read_bytes() == b"original" and msg["code"] == "output_exists", "Overwrite")
        else:
            check(not target.exists(), "Refused output written")
        if case == "oversize":
            check("3314" in msg["reason"] and "3313" in msg["reason"], "Capacity reply")
    check(not list(work.glob(".vdcode-*")), "Staging leak")
    if observe:
        check(EXE in seen, "No executable observation")
    return msg, sorted(seen) if observe else ms


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("base", "candidate", "work"):
        parser.add_argument(field, type=lambda x: Path(x).resolve())
    args = parser.parse_args()
    args.work.mkdir()
    folders = {"base": args.base, "candidate": args.candidate}
    info = {key: inventory(folder) for key, folder in folders.items()}
    old, new = info.values()
    check(old.keys() == new.keys(), "Package membership changed")
    changed = sorted(name for name in old if old[name] != new[name])
    check(set(changed) <= {EXE, LIB} and EXE in changed, "Unexpected build differences")
    check(contents(args.base / LIB) == contents(args.candidate / LIB), "Library contents differ")
    summary = {key: {"files": len(data), "bytes": sum(row[0] for row in data.values()),
                     "changed": {name: data[name] for name in changed}} for key, data in info.items()}
    print("Build files", len(old), "changes", changed, "library members match")
    (args.work / "oversize.bin").write_bytes(b"A" * 3314)
    (args.work / "exists.bin").write_bytes(b"x")
    (args.work / "valid.bin").write_bytes(bytes(i % 256 for i in range(3313)))
    expected = {}
    for kind, folder in folders.items():
        summary[kind]["observed"] = {}
        summary[kind]["ms"] = {k: [] for k in CASES}
        for case in CASES:
            msg, modules = test(folder / EXE, case, args.work, kind, True)
            check(expected.setdefault(case, msg) == msg, "Changed CLI reply")
            summary[kind]["observed"][case] = modules
            print(kind, case, "cv2.pyd" in modules, any("openblas" in m for m in modules))
    for i, pair in enumerate(PAIRS):
        for kind in pair:
            for case in CASES:
                msg, ms = test(folders[kind] / EXE, case, args.work, f"{i}-{kind}")
                check(msg == expected[case], "Non-repeatable CLI reply")
                summary[kind]["ms"][case].append(ms)
    for kind in folders:
        summary[kind]["median_ms"] = {k: round(median(series), 2)
                                      for k, series in summary[kind]["ms"].items()}
        print(kind, "median ms", summary[kind]["median_ms"])
    (args.work / "paired.json").write_bytes((json.dumps(summary, indent=2) + "\n").encode())
    print("PASS identical JSON replies, boundary image digests, refusal and cleanup checks")


if __name__ == "__main__":
    main()
