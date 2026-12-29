"""Exercise Python and native implementations on both supported profiles and all grids."""
import json
import os
from pathlib import Path
import sys
import tempfile

import cv2
import numpy as np

import build

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "research/A0"))
from decoder import decode_image
import experiment
import verify


def fixtures(folder):
    cases = []
    for grid in (64, 96, 128, 192):
        for profile in (1, 3):
            capacity = 223 * verify.params(grid, profile)[0] - 32
            for length in (0, 37, capacity):
                payload = bytes((i * 73 + grid * 10 + profile * 29 + i // 8) & 255
                                for i in range(length))
                rows = verify.encode(grid, profile, payload)["matrix"]
                data = np.asarray([list(map(int, row)) for row in rows], dtype=np.int8)
                path = folder / f"g{grid}-p{profile}-{length}.png"
                assert cv2.imwrite(str(path), experiment.render(data, 2))
                cases.append(dict(path=str(path), payload_hex=payload.hex(), grid=grid,
                                  profile=profile, case="reference", length=len(payload)))
    return cases


def main(godot, output):
    with tempfile.TemporaryDirectory(prefix="vd-parity-") as temp:
        folder = Path(temp)
        original = folder / "python.json"
        native = folder / "native.json"
        original.write_text(json.dumps(fixtures(folder)), encoding="utf-8")
        os.environ.update(NATIVE_M001_PYTHON_MANIFEST=str(original),
                          NATIVE_M001_NATIVE_MANIFEST=str(native),
                          NATIVE_M001_NATIVE_DIR=str(folder / "native"))
        build.build(godot, output.resolve(), True)
        generated = json.loads(native.read_bytes())
        assert len(generated) == 8
        for case in generated:
            assert decode_image(case["path"]).hex() == case["payload_hex"], case["grid"]
        print("PASS 24 Python to Godot and 8 Godot to Python PNG fixtures")


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))
