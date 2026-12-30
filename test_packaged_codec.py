from hashlib import sha256
import json
import subprocess
import tempfile
from pathlib import Path


def run(exe: Path, *args):
    proc = subprocess.run(
        [str(exe), *map(str, args)],
        capture_output=True,
        text=True,
        check=False,
    )
    stream = proc.stdout if proc.returncode == 0 else proc.stderr
    try:
        payload = json.loads(stream)
    except json.JSONDecodeError as exc:
        raise AssertionError(
            f"codec emitted non-JSON status (exit {proc.returncode}):\n"
            f"stdout={proc.stdout}\nstderr={proc.stderr}"
        ) from exc
    return proc.returncode, payload


def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--exe", required=True, type=Path)
    exe = parser.parse_args().exe.resolve()
    if not exe.is_file():
        raise SystemExit(f"codec executable not found: {exe}")

    samples = [
        b"",
        b"\x00",
        b"Hello, VDCode!",
        bytes((0, 255, 128, 13, 10, 65, 0)),
        bytes((i * 37 + 11) % 256 for i in range(3313)),
        b" leading/trailing ",
        b"line1\r\nline2\n\n",
        "中文提示词".encode("utf-8"),
        b"\xef\xbb\xbfBOM",
        "emoji 🚀 and combining e\u0301".encode("utf-8"),
    ]
    with tempfile.TemporaryDirectory(prefix="vdcode packaged codec ") as tmp:
        root = Path(tmp)
        for index, raw in enumerate(samples):
            source = root / f"input {index}.bin"
            image = root / f"card {index}.png"
            output = root / f"recovered {index}.bin"
            source.write_bytes(raw)
            code, result = run(exe, "encode", "--input", source, "--output", image)
            assert code == 0 and result.get("status") == "verified", result
            code, result = run(exe, "decode", "--image", image, "--output", output)
            assert code == 0 and result.get("status") == "verified", result
            assert output.read_bytes() == raw, f"packaged byte mismatch on fixture {index}"
            print("EXACT", index, len(raw), sha256(raw).hexdigest())
            code, result = run(exe, "encode", "--input", source, "--output", image)
            assert code != 0 and result.get("status") == "failure", "overwrite was not refused"

        corrupt = root / "damaged.png"
        corrupt.write_bytes(b"!" + image.read_bytes()[1:])
        refused = root / "damaged.recovered"
        code, result = run(exe, "decode", "--image", corrupt, "--output", refused)
        assert code == 1 and result.get("status") == "failure" and result.get("reason"), result
        assert not refused.exists(), "damaged PNG produced an output"

        oversized = root / "oversized.bin"
        oversized.write_bytes(b"x" * 3314)
        code, result = run(exe, "encode", "--input", oversized, "--output", root / "oversized.png")
        assert code != 0 and result.get("status") == "failure", "oversized payload was accepted"
        assert not (root / "oversized.png").exists(), "oversized payload left a PNG"
        print("REJECT damaged PNG and 3314 bytes without output")

    print("packaged codec byte-exact, Unicode-path, overwrite and capacity tests passed")


if __name__ == "__main__":
    main()
