import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BRIDGE = ROOT / "vdcode_codec_bridge.py"

def call(*args):
    p = subprocess.run([sys.executable, str(BRIDGE), *map(str, args)], cwd=ROOT, capture_output=True, text=True)
    raw = p.stdout if p.returncode == 0 else p.stderr
    return p.returncode, json.loads(raw)

def main():
    samples = [b"", b" leading/trailing ", b"line1\\r\\nline2", "中文提示词".encode("utf-8"), b"\\xef\\xbb\\xbfBOM"]
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        for i, data in enumerate(samples):
            src, png, out = root / f"in{i}.bin", root / f"card{i}.png", root / f"out{i}.bin"
            src.write_bytes(data)
            code, result = call("encode", "--input", src, "--output", png)
            assert code == 0 and result["status"] == "verified", result
            code, result = call("decode", "--image", png, "--output", out)
            assert code == 0 and result["status"] == "verified", result
            assert out.read_bytes() == data
            code, result = call("encode", "--input", src, "--output", png)
            assert code != 0 and result["status"] == "failure"
        big = root / "big.bin"
        big.write_bytes(b"x" * 3314)
        code, result = call("encode", "--input", big, "--output", root / "big.png")
        assert code != 0 and result["status"] == "failure"
    print("codec bridge tests passed")

if __name__ == "__main__":
    main()
