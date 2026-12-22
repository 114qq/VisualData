import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BRIDGE = ROOT / "vdcode_codec_bridge.py"


def call(*args):
    p = subprocess.run(
        [sys.executable, str(BRIDGE), *map(str, args)],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    raw = p.stdout if p.returncode == 0 else p.stderr
    return p.returncode, json.loads(raw)


def main():
    samples = [
        b"",
        b" leading/trailing ",
        b"line1\r\nline2\n\n",
        "中文提示词".encode("utf-8"),
        b"\xef\xbb\xbfBOM",
        "emoji 🚀 and combining e\u0301".encode("utf-8"),
    ]
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        for index, data in enumerate(samples):
            source = root / f"in-{index}.bin"
            image = root / f"card-{index}.png"
            recovered = root / f"out-{index}.bin"
            source.write_bytes(data)
            code, result = call("encode", "--input", source, "--output", image)
            assert code == 0 and result["status"] == "verified", result
            code, result = call("decode", "--image", image, "--output", recovered)
            assert code == 0 and result["status"] == "verified", result
            assert recovered.read_bytes() == data, f"byte mismatch for fixture {index}"
            code, result = call("encode", "--input", source, "--output", image)
            assert code != 0 and result["status"] == "failure", "existing output was overwritten"
        oversized = root / "oversized.bin"
        oversized.write_bytes(b"x" * 3314)
        code, result = call("encode", "--input", oversized, "--output", root / "oversized.png")
        assert code != 0 and result["status"] == "failure", "oversized input was accepted"
    print("codec bridge byte-exact and refusal tests passed")


if __name__ == "__main__":
    main()
