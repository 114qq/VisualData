"""Run from the candidate worktree with the #50 worktree path as an argument."""
import hashlib
import json
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def measure(build, folder, label, index):
    output = folder / f"{label}-{index}.bin"
    command = [sys.executable, "vdcode_codec_bridge.py", "decode", "--image",
               folder / "fixture.png", "--output", output]
    if label == "candidate":
        command.extend(["--inspect-raster", folder / f"input-{index}.l8"])
    start = time.perf_counter()
    reply = subprocess.run(command, check=True, cwd=build, capture_output=True)
    elapsed = time.perf_counter() - start
    info = json.loads(reply.stdout)
    assert info["status"] == "verified" and output.read_bytes() == (folder / "source.bin").read_bytes()
    if label == "candidate":
        assert info["inspection"]["region"] == [72, 144, 576, 576]
        assert (folder / f"input-{index}.l8").stat().st_size == 720 * 900
    print(label, index, f"{elapsed * 1000:.1f} ms", "exact")
    return elapsed


with tempfile.TemporaryDirectory() as directory:
    folder = Path(directory)
    baseline = Path(sys.argv[1]).resolve()
    print("base", subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=baseline, text=True).strip())
    (folder / "source.bin").write_bytes(b"line1\r\nline2\n\n")
    subprocess.run([sys.executable, "make_vdcode.py", folder / "source.bin",
                    folder / "fixture.png"], cwd=baseline, check=True)
    print("portrait sha256", hashlib.sha256((folder / "fixture.png").read_bytes()).hexdigest())
    builds = {"baseline": baseline, "candidate": Path.cwd()}
    times = {name: [] for name in builds}
    for i in range(6):
        for label in (reversed(builds) if i % 2 else builds):
            elapsed = measure(builds[label], folder, label, i)
            if i > 0:
                times[label].append(elapsed)
    for label, samples in times.items():
        print(label, "median of 5 fresh CLI processes after one warm-up", round(statistics.median(samples)*1000, 1), "ms")
    print("observed ratio", round(statistics.median(times["baseline"]) / statistics.median(times["candidate"]), 2))
