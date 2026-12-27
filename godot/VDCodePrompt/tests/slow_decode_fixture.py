"""Slow synthetic process for the Godot desktop decode lifecycle test."""

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("command", choices=["decode"])
parser.add_argument("--image", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
parser.add_argument("--inspect-raster", type=Path)
args = parser.parse_args()
kind = args.image.stem
workspace = args.output.parent

if kind in ("slow", "closing"):
    stage = workspace / ".vdcode-test"
    stage.mkdir()
    (stage / "partial.bin").write_bytes(b"partial")
    (workspace / "started").touch()
    time.sleep(3 if kind == "slow" else 15)

if kind == "invalid":
    (workspace / "partial-output.bin").write_bytes(b"truncated")
    print(json.dumps({"status": "failure", "reason": "invalid or oversized raster image"}), file=sys.stderr)
    sys.exit(1)

payload = kind.encode("utf-8") + b"\r\n"
args.output.write_bytes(payload)
print(json.dumps({
    "status": "verified",
    "operation": "decode",
    "output_bytes": len(payload),
    "output_sha256": "invalid-test-digest" if kind == "bad-digest" else hashlib.sha256(payload).hexdigest(),
}))
