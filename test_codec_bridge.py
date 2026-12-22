import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BRIDGE = ROOT / "vdcode_codec_bridge.py"


def call(command, cwd, *args):
    p = subprocess.run(
        [*command, *map(str, args)],
        cwd=cwd,
        capture_output=True,
        text=True,
    )
    raw = p.stdout if p.returncode == 0 else p.stderr
    return p.returncode, json.loads(raw)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--codec-exe", type=Path, help="test the built standalone codec instead of source")
    args = parser.parse_args()
    command = [str(args.codec_exe.resolve())] if args.codec_exe else [sys.executable, str(BRIDGE)]
    cwd = args.codec_exe.resolve().parent if args.codec_exe else ROOT
    help_result = subprocess.run([*command, "--help"], cwd=cwd, capture_output=True, text=True)
    assert help_result.returncode == 0, help_result.stderr
    print("--help: PASS")
    samples = [
        b"",
        b" leading/trailing ",
        b"line1\r\nline2\n\n",
        "中文提示词".encode("utf-8"),
        b"\xef\xbb\xbfBOM",
        "emoji 🚀 and combining e\u0301".encode("utf-8"),
    ]
    with tempfile.TemporaryDirectory(prefix="VDCode space \u4e2d\u6587 ") as directory:
        root = Path(directory)
        for index, data in enumerate(samples):
            source = root / f"in-{index}.bin"
            image = root / f"card-{index}.png"
            recovered = root / f"out-{index}.bin"
            source.write_bytes(data)
            code, result = call(command, cwd, "encode", "--input", source, "--output", image)
            assert code == 0 and result["status"] == "verified", result
            code, result = call(command, cwd, "decode", "--image", image, "--output", recovered)
            assert code == 0 and result["status"] == "verified", result
            assert recovered.read_bytes() == data, f"byte mismatch for fixture {index}"
            assert result["output_sha256"] == hashlib.sha256(data).hexdigest()
            image_bytes = image.read_bytes()
            code, result = call(command, cwd, "encode", "--input", source, "--output", image)
            assert code != 0 and result["status"] == "failure", "existing image was overwritten"
            assert image.read_bytes() == image_bytes
            code, result = call(command, cwd, "decode", "--image", image, "--output", recovered)
            assert code != 0 and result["status"] == "failure", "existing decoded output was overwritten"
            assert recovered.read_bytes() == data
            print(f"fixture {index}: {len(data)} bytes, sha256={hashlib.sha256(data).hexdigest()}, exact roundtrip + both overwrite refusals PASS")
        oversized = root / "oversized.bin"
        oversized.write_bytes(b"x" * 3314)
        code, result = call(command, cwd, "encode", "--input", oversized, "--output", root / "oversized.png")
        assert code != 0 and result["status"] == "failure", "oversized input was accepted"
        assert not (root / "oversized.png").exists()
        print("3314-byte oversized input refusal: PASS")
    print("codec bridge byte-exact and refusal tests passed")


if __name__ == "__main__":
    main()
