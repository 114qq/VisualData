"""Measure a packaged VDCode bridge with fixed synthetic inputs."""

import argparse
import hashlib
import json
import subprocess
import tempfile
import time
from pathlib import Path
from statistics import median


def observe(executable, target, *args):
    start = time.perf_counter_ns()
    seen_sizes = set()
    with subprocess.Popen([str(executable), *map(str, args)], stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
        while proc.poll() is None:
            try:
                seen_sizes.add(target.stat().st_size)
            except FileNotFoundError:
                pass
            time.sleep(0.005)
        stdout, stderr = proc.communicate()
    elapsed_ms = (time.perf_counter_ns() - start) / 1_000_000
    if proc.returncode:
        raise RuntimeError(stderr.decode("utf-8", errors="replace"))
    if json.loads(stdout)["status"] != "verified":
        raise RuntimeError(stdout)
    return round(elapsed_ms, 2), sorted(size for size in seen_sizes if size < target.stat().st_size)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    parser.add_argument("--runs", type=int, default=3)
    args = parser.parse_args()
    executable = args.executable.resolve()
    print(json.dumps({"codec_sha256": hashlib.sha256(executable.read_bytes()).hexdigest(), "runs": args.runs}))
    with tempfile.TemporaryDirectory(prefix="vdcode-measure-") as directory:
        root = Path(directory)
        for payload in (b"\xef\xbb\xbfVDCode timing fixture\r\n", bytes(range(251)) * 13 + bytes(range(50))):
            records = []
            for index in range(args.runs):
                source = root / f"source-{index}.bin"
                image = root / f"preview-{index}.png"
                saved = root / f"saved-{index}.png"
                recovered = root / f"recovered-{index}.bin"
                source.write_bytes(payload)
                results = {
                    "encode": observe(executable, image, "encode", "--input", source, "--output", image),
                    "save_png": observe(executable, saved, "save-png", "--input", image, "--output", saved),
                    "decode": observe(executable, recovered, "decode", "--image", saved, "--output", recovered),
                }
                if saved.read_bytes() != image.read_bytes() or recovered.read_bytes() != payload:
                    raise AssertionError("PNG or payload bytes changed")
                records.append(results)
                print(json.dumps({"bytes": len(payload), "trial": index + 1, "operations": results}))
                for file in (source, image, saved, recovered):
                    file.unlink()
            print(json.dumps({
                "bytes": len(payload),
                "median_ms": {op: round(median(row[op][0] for row in records), 2) for op in records[0]},
                "trials_with_incomplete_output": {op: sum(bool(row[op][1]) for row in records) for op in records[0]},
            }))


if __name__ == "__main__":
    main()
