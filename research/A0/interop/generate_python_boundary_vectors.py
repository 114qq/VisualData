"""Generate JavaScript interop fixtures using the pinned A0.1 Python reference."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

A0_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(A0_DIR))
import verify  # noqa: E402 — pinned A0.1 reference implementation

SOURCE_COMMIT = "71940589dad9eb58b82ce35c24534aff9ed3f761"
records = []
for grid in (64, 96, 128, 192):
    for profile in (1, 3):
        block_count, encoded_bytes, multiplier = verify.params(grid, profile)
        maximum = 223 * block_count - 32
        for length in (0, 1, maximum - 1, maximum):
            payload = bytes(((index * 73 + 19) & 0xff) for index in range(length))
            encoded = verify.encode(grid, profile, payload)
            records.append([
                grid,
                profile,
                length,
                hashlib.sha256(payload).hexdigest(),
                encoded["header"],
                encoded["a"],
                encoded["header_slots"],
                hashlib.sha256(bytes.fromhex(encoded["frame"])).hexdigest(),
                hashlib.sha256(bytes.fromhex(encoded["interleaved"])).hexdigest(),
                hashlib.sha256(bytes.fromhex(encoded["placed"])).hexdigest(),
                encoded["matrix_sha256"],
            ])

compact = json.loads((A0_DIR / "vectors.json").read_bytes())
for fixture in compact["cases"]:
    encoded = verify.encode(
        fixture["g"], fixture["profile"], bytes.fromhex(fixture["payload"])
    )
    for key in ("header", "a", "header_slots", "matrix_sha256"):
        if encoded[key] != fixture[key]:
            raise ValueError(f"Compact fixture mismatch in {key}")
    if hashlib.sha256(bytes.fromhex(encoded["frame"])).hexdigest() != fixture["frame_sha256"]:
        raise ValueError("Compact fixture mismatch in frame_sha256")

output = {
    "source": f"research/A0/verify.py at main {SOURCE_COMMIT}",
    "generator": "research/A0/interop/generate_python_boundary_vectors.py",
    "payload_pattern": "byte[i] = (i*73 + 19) mod 256",
    "cross_checked_compact_fixtures": len(compact["cases"]),
    "cases": len(records),
    "fields": ["g", "profile", "payload_length", "payload_sha256", "header", "a", "header_slots", "frame_sha256", "interleaved_sha256", "placed_sha256", "matrix_sha256"],
    "vectors": records,
}
output_path = Path(__file__).resolve().parent / "javascript" / "python-boundary-vectors.json"
output_path.write_bytes((json.dumps(output, separators=(",", ":")) + "\n").encode("utf-8"))
print(json.dumps({
    "status": "PASS",
    "source_commit": SOURCE_COMMIT,
    "cases": len(records),
    "compact_fixtures_cross_checked": len(compact["cases"]),
    "output": str(output_path),
}, indent=2))
