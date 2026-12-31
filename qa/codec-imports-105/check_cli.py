"""Exercise separate dependencies and both CLI streams, including valid readback."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import tempfile

SAMPLES = Path(__file__).resolve().parents[2] / "packaging" / "samples"
IMAGE = SAMPLES / "binary.bin.png"
BINARY = SAMPLES / "binary.bin"
REASON = "VDCode could not load its image libraries. Extract the full package again or reinstall VDCode."


def run(exe, lock, root):
    source = root / "boundary.bin"
    source.write_bytes(bytes(i % 256 for i in range(3313)))
    large = root / "too-big.bin"
    large.write_bytes(b"z" * 3314)
    errors = []
    for operation in ("encode", "decode", "inspect", "oversize", "conflict", "save-bytes", "save-png"):
        dest = root / (operation + (".png" if operation in ("encode", "save-png") else ".bin"))
        raster = root / "sampler.l8"
        if operation == "conflict":
            dest.write_bytes(b"keep")
        if operation in ("decode", "inspect"):
            command = ["decode", "--image", IMAGE]
            if operation == "inspect":
                command += ["--inspect-raster", raster]
        elif operation.startswith("save-"):
            command = [operation, "--input", BINARY if operation == "save-bytes" else IMAGE]
        else:
            command = ["encode", "--input", source if operation == "encode" else large]
        job = subprocess.run([exe, *command, "--output", dest], capture_output=True, cwd=root, timeout=45)
        unavailable = ((operation in ("decode", "inspect") and lock in ("cv2.pyd", "*openblas*.dll"))
                       or (operation == "encode" and lock != "none"))
        failure = unavailable or operation in ("oversize", "conflict")
        wire, unused = (job.stderr, job.stdout) if failure else (job.stdout, job.stderr)
        try:
            if job.returncode != int(failure) or unused or len(wire.splitlines()) != 1:
                raise ValueError("stream contract")
            record = json.loads(wire)
            if failure:
                if record["status"] != "failure":
                    raise ValueError("missing failure")
                if unavailable and (record.get("code") != "codec_unavailable" or record.get("reason") != REASON):
                    raise ValueError("unusable diagnostic")
                if operation == "conflict":
                    if record.get("code") != "output_exists" or dest.read_bytes() != b"keep":
                        raise ValueError("conflict")
                elif dest.exists():
                    raise ValueError("partial output")
                if operation == "oversize" and "3314" not in record["reason"]:
                    raise ValueError("wrong early refusal")
            else:
                if record["status"] != "verified":
                    raise ValueError("unexpected failure")
                data = dest.read_bytes()
                if operation == "encode":
                    if (record["verified_sha256"] != hashlib.sha256(source.read_bytes()).hexdigest()
                            or record["output_sha256"] != hashlib.sha256(data).hexdigest()):
                        raise ValueError("wrong digest")
                elif data != (IMAGE if operation == "save-png" else BINARY).read_bytes():
                    raise ValueError("wrong bytes")
            if operation == "inspect" and not failure:
                if not raster.stat().st_size:
                    raise ValueError("missing raster")
                raster.unlink()
            if raster.exists() or list(root.glob(".vdcode-*")):
                raise ValueError("staged artifact")
            print("PASS", lock, operation, record.get("code", record["status"]))
        except (KeyError, ValueError, OSError) as exc:
            errors.append(operation)
            print("FAIL", lock, operation, type(exc).__name__, "exit", job.returncode,
                  "stdout_bytes", len(job.stdout), "stderr_lines", len(job.stderr.splitlines()),
                  "ImportError", b"ImportError" in job.stderr)
    return errors


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        sys.exit(int(bool(run(sys.argv[1], sys.argv[2], Path(folder)))))
