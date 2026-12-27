from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
LAUNCHER = PROJECT_DIR / "tools" / "m001_native_cli.py"


def run(*args: str, cwd: Path, environment: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(LAUNCHER), *args],
        cwd=cwd,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
        check=False,
    )


def parse_one_json_line(output: str) -> dict:
    lines = [line for line in output.splitlines() if line.strip()]
    assert len(lines) == 1, f"expected exactly one JSON line, got: {output!r}"
    result = json.loads(lines[0])
    assert isinstance(result, dict)
    return result


def main() -> None:
    environment = os.environ.copy()
    environment.pop("VDCODE_CALLER_CWD", None)
    payload = b"\xef\xbb\xbfNative wrapper / UTF-8 \xe2\x9c\x93\r\nsecond line\n"

    with tempfile.TemporaryDirectory(prefix="native CLI wrapper ") as temporary:
        root = Path(temporary)
        source = root / "source input.bin"
        image = root / "encoded card.png"
        recovered = root / "decoded output.bin"
        source.write_bytes(payload)

        encoded = run(
            "encode", "--output", image.name, "--input", source.name,
            cwd=root, environment=environment,
        )
        assert encoded.returncode == 0, encoded.stderr
        assert encoded.stderr == "", encoded.stderr
        encode_result = parse_one_json_line(encoded.stdout)
        assert encode_result.get("status") == "verified", encode_result
        assert encode_result.get("input_sha256") == hashlib.sha256(payload).hexdigest()

        decoded = run(
            "decode", "--output", recovered.name, "--image", image.name,
            cwd=root, environment=environment,
        )
        assert decoded.returncode == 0, decoded.stderr
        assert decoded.stderr == "", decoded.stderr
        decode_result = parse_one_json_line(decoded.stdout)
        assert decode_result.get("status") == "verified", decode_result
        assert decode_result.get("utf8") is True
        assert decode_result.get("output_sha256") == hashlib.sha256(payload).hexdigest()
        assert recovered.read_bytes() == payload

        failed = run(
            "encode", "--input", "missing input.bin", "--output", "must not exist.png",
            cwd=root, environment=environment,
        )
        assert failed.returncode == 1, (failed.returncode, failed.stdout, failed.stderr)
        assert failed.stdout == "", failed.stdout
        failure_result = parse_one_json_line(failed.stderr)
        assert failure_result.get("status") == "failure", failure_result
        assert not (root / "must not exist.png").exists()

    print("M001 native CLI wrapper: PASS (caller-relative paths, clean JSON streams, exact bytes)")


if __name__ == "__main__":
    main()
