"""CI harness. The two user-facing launchers do not require this file or Python."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
PIN = json.loads((HERE / "candidate.json").read_bytes())
WINDOWS = sys.platform == "win32"
EXPECTED = bytes.fromhex("00 ff 80 0d 0a 41 00")


def require(value, message):
    if not value:
        raise RuntimeError(message)


def check(archive):
    target = "Windows" if WINDOWS else "Linux"
    require(WINDOWS or sys.platform == "linux", "Unsupported host")
    require(os.environ["PRODUCT_SHA"] == PIN["source_commit"], "Unexpected product revision")
    package = PIN["packages"][target]
    require(archive.name == package["archive"], "Unexpected package name")
    require(hashlib.sha256(archive.read_bytes()).hexdigest() == package["package_sha256"],
            "Archive does not match the pinned product")
    print(target, PIN["source_commit"], package["package_sha256"], flush=True)

    # Only the hash-checked release is unpacked, into a new scratch directory.
    work = Path(tempfile.mkdtemp(prefix="VisualData QA ! ", dir=os.environ["RUNNER_TEMP"])).resolve()
    script = "Check-VisualData.cmd" if WINDOWS else "check-visualdata.sh"
    if WINDOWS:
        install = work / "Windows"
        with zipfile.ZipFile(archive) as bundle:
            bundle.extractall(install)
        command = [str(Path(os.environ["SystemRoot"]) / "System32" / "cmd.exe"), "/d", "/c", script]
    else:
        subprocess.run(["tar", "-xzf", str(archive), "-C", str(work)], check=True)
        install = work / "VisualData-0.1-linux-x86_64"
        require((install / "COMMIT.txt").read_text().strip() == PIN["source_commit"], "Wrong Linux build")
        command = ["/bin/bash", script]
    shutil.copyfile(HERE / script, work / script)
    sample = install / "samples" / "binary.bin"
    require(sample.resolve().is_relative_to(work) and not sample.is_symlink(), "Unexpected sample path")
    require(sample.read_bytes() == EXPECTED, "Unexpected sample bytes")
    scratch = work / "test results"
    scratch.mkdir()
    env = dict(os.environ, TEMP=str(scratch), TMPDIR=str(scratch), VISUALDATA_CHECK_BATCH="1")

    def invoke(success, label):
        result = subprocess.run(command, cwd=work, env=env, capture_output=True, timeout=120)
        transcript = result.stdout + result.stderr
        for line in transcript.splitlines():
            if not line.startswith(b"Results in "):
                print(line.decode("utf-8", errors="replace"))
        require((result.returncode == 0) == success, label + " exit status")
        require((b"PASS - VisualData" in transcript) == success, label + " success indicator")
        if not success:
            require(b"FAIL - VisualData" in transcript and b"checking the supplied PNG" in transcript,
                    "Expected the byte mismatch to stop this run")
        print(label, "exit", result.returncode, flush=True)

    invoke(True, "first run")
    invoke(True, "repeat without overwrite")
    folders = sorted(scratch.glob("VisualData-check-*"))
    require(len(folders) == 2, "Expected two separate output directories")
    for folder in folders:
        for filename in ("sample.bin", "decoded.bin", "recovered.bin"):
            require((folder / filename).read_bytes() == EXPECTED, "Saved bytes differ")
        require((folder / "new.png").read_bytes() == (folder / "attachment.png").read_bytes(),
                "Saved PNG differs")
    require(sample.read_bytes() == EXPECTED, "Self-check changed the input")
    # Only this scratch extraction is altered. Keep a valid PNG and replace
    # the raw reference with a different file of the same length.
    sample.write_bytes(b"changed")
    invoke(False, "mismatched reference")
    require(all((f / "recovered.bin").read_bytes() == EXPECTED for f in folders),
            "An earlier result changed")
    print("PASS two exact round trips and one expected mismatch")


if __name__ == "__main__":
    package = PIN["packages"]["Windows" if WINDOWS else "Linux"]
    check(Path(sys.argv[1]).resolve() / package["archive"])
