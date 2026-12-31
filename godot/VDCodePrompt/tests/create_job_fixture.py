"""Controlled process responses for the desktop Create lifecycle regression."""

import argparse
import hashlib
import json
from pathlib import Path
import sys
import time


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("scenario")
    parser.add_argument("operation", choices=["encode"])
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    mode = args.scenario
    root = Path(__file__).resolve().parents[3]
    raw = args.input.read_bytes()
    workspace = args.input.parent
    if mode == "barrier":
        (workspace / "started").touch()
        # The parent owns stdin. No sleep determines either ordering.
        sys.stdin.buffer.read(1)
        return 9
    if mode in ("slow", "running"):
        stage = workspace / ".vdcode-incomplete"
        stage.mkdir()
        (stage / "partial.png").write_bytes(b"partial")
        (workspace / "started").touch()
        time.sleep(2 if mode == "slow" else 15)

    if mode in ("slow", "running", "real"):
        sys.path.insert(0, str(root))
        from vdcode_codec_bridge import encode

        encode(args.input, args.output)
        return 0

    if mode == "unavailable":
        print(json.dumps({"status": "failure", "code": "codec_unavailable",
                          "reason": "private diagnostic"}), file=sys.stderr)
        return 1

    if mode == "failure":
        print(json.dumps({"status": "failure", "reason": "synthetic error"}), file=sys.stderr)
        return 5

    # Return a valid card for a different payload, or corrupt the container.
    sample = root / "packaging" / "samples"
    png = (sample / "binary.bin.png").read_bytes()
    recovered = (sample / "binary.bin").read_bytes()
    if mode == "signature":
        png = b"invalid!" + png[8:]
    elif mode == "dimensions":
        png = png[:16] + (50000).to_bytes(4, "big") + png[20:]
    elif mode == "large":
        png += bytes(16_000_001 - len(png))
    elif mode == "truncated":
        png = png[:29]

    args.output.write_bytes(png)
    reply = json.dumps({
        "status": "verified",
        "operation": "encode",
        "input_bytes": len(raw),
        "output_bytes": str(len(png)) if mode == "bad_length" else len(png),
        "input_sha256": hashlib.sha256(raw).hexdigest(),
        "verified_sha256": hashlib.sha256(recovered).hexdigest(),
        "output_sha256": hashlib.sha256(png).hexdigest(),
    })
    if mode == "stdout":
        # A naive truncation would leave valid JSON and only whitespace.
        reply = reply.ljust(16384) + "unexpected trailing bytes"
    if mode == "stderr":
        sys.stderr.write("x" * 16385)
    print(reply)
    return 4 if mode == "nonzero" else 0


if __name__ == "__main__":
    sys.exit(main())
