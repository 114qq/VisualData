"""Check the original PR's file hashes against Git objects, not modified worktree files."""
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "97a3e85fdc371092f105a7286f944f47bd62d419"
DIR = "research/A0/interop/"
FILES = {
    "encoder": "javascript/m001-rev0-encoder.mjs",
    "tests": "javascript/test.mjs",
    "javascript_readme": "javascript/README.md",
    "python_boundary_vectors": "javascript/python-boundary-vectors.json",
    "python_vector_generator": "generate_python_boundary_vectors.py",
    "raw_tap": "javascript/results-20261231.tap",
    "handoff": "HANDOFF-20261231.md",
    "interop_readme": "README.md",
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def blob(path):
    return git("show", BASE + ":" + DIR + path)


def main():
    record = json.loads(blob("javascript/results-20261231.json"))
    print("Original report on", BASE)
    for ref in (record["baseline_commit"], BASE):
        sha = git("rev-parse", ref + ":research/A0/verify.py").decode().strip()
        if sha != record["baseline_python_verify_git_blob_sha1"]:
            raise ValueError("Reference mismatch at " + ref)
        print(ref, "verify.py", sha)
    observed = {key: hashlib.sha256(blob(path)).hexdigest() for key, path in FILES.items()}
    if observed != record["file_sha256"]:
        raise ValueError("Different source artifacts " + str(observed))
    print("PASS", len(observed), "original SHA-256 entries")
    for key, path in FILES.items():
        data = (ROOT / DIR / path).read_bytes()
        print(key, "working bytes", len(data), "sha256", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
