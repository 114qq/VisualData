"""Control delivery of the save acknowledgement, never use real user files."""

import json
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import vdcode_codec_bridge as bridge


def main():
    mode, action, in_flag, source_name, out_flag, dest_name = sys.argv[1:]
    assert (in_flag, out_flag) == ("--input", "--output")
    source, destination = Path(source_name), Path(dest_name)
    data = source.read_bytes()
    workspace = source.parent
    if mode == "slow":
        time.sleep(1.5)
    if mode == "denied":
        print(json.dumps({"status": "failure", "reason": "injected permission denial"}), file=sys.stderr)
        return 1
    receipt = {"status": "verified", "operation": action, "output_bytes": len(data)}
    if mode == "lie":
        destination.write_bytes(b"x" * len(data))
    elif mode != "absent":
        save = {"save-bytes": bridge.save_bytes, "save-png": bridge.save_png}[action]
        # The bridge captures stdout as the default argument to emit.
        # Intercept that call so the fixture controls the one acknowledgement.
        receipt = {}
        bridge.emit = receipt.update
        save(source, destination)
    if mode in ("held", "held_lost"):
        (workspace / "published").touch()
        deadline = time.monotonic() + 10
        while not (workspace / "release").exists() and time.monotonic() < deadline:
            time.sleep(0.01)
    if mode == "late_failure":
        print(json.dumps({"status": "failure", "reason": "injected cleanup failure"}), file=sys.stderr)
        return 1
    if mode in ("lost", "held_lost"):
        return 4
    if mode == "duplicate":
        print(json.dumps(receipt))
    if mode == "wrong_operation":
        receipt["operation"] = "encode"
    if mode == "bad_length":
        receipt["output_bytes"] = str(len(data))
    if mode == "oversize":
        sys.stderr.write("!" * 20000)
        time.sleep(0.2)
        # Marker outside the workspace proves the writer was allowed to finish.
        destination.with_suffix(".done").touch()
    print(json.dumps(receipt))
    return 0


if __name__ == "__main__":
    sys.exit(main())
