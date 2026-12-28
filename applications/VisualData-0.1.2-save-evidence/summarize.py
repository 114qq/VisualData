"""Summarize all observed Save timings, including setup and frame waits."""
from pathlib import Path
import json
import re
from statistics import median

ROOT = Path(__file__).resolve().parent
ORDER = ("baseline", "candidate", "candidate", "baseline")
FIXTURES = ("empty", "binary", "bom-mixed", "maximum")
samples = []
for number, build in enumerate(ORDER, start=1):
    for role, extension in (("produce", ".png"), ("consume", ".recovered")):
        path = ROOT / "frames" / f"probe-{number}-{build}-{role}.txt"
        text = path.read_text(encoding="utf-8")
        if "Exchange failures: 0" not in text or "Exit code: 0" not in text or "ERROR:" in text:
            raise ValueError(f"invalid probe {path.name}")
        timings = re.findall(r"^SAVE_MEASURE (\S+) handler_usec=(\d+)\nFRAME \1 worst_us=(\d+) elapsed_us=(\d+) frames=(\d+)$", text, re.M)
        if [row[0] for row in timings] != [case + extension for case in FIXTURES]:
            raise ValueError(f"incomplete probe {path.name}")
        for name, handler, gap, elapsed, frames in timings:
            samples.append({"round": number, "build": build, "file": name, "handler_us": int(handler),
                            "peak_gap_us": int(gap), "elapsed_us": int(elapsed), "frames": int(frames)})

results = {}
for build in ("baseline", "candidate"):
    items = [sample for sample in samples if sample["build"] == build]
    results[build] = {"samples": len(items)}
    for metric in ("handler_us", "peak_gap_us", "elapsed_us", "frames"):
        values = [item[metric] for item in items]
        results[build][metric] = {"min": min(values), "median": median(values), "max": max(values)}
print(json.dumps(results, indent=2))
