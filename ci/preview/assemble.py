"""Assemble an owner preview offline from digest-checked, same-run Actions artifacts."""
import argparse
from io import BytesIO
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile

from notices import ROOT, validate

sys.path.insert(0, str(ROOT / "launch"))
from build import build, validate_manifest
from verify_preview import check, digest, verify

INPUTS = {
    "main": "71940589dad9eb58b82ce35c24534aff9ed3f761",
    "#93": "8ebf2f9bea1e0c403b5a28e7b07dddc55762c37d",
    "#98": "446bb9a949608b662f8ea1a8798b6ebacb613f96",
    "#104": "f0723aca80c1c342aa7ef7443fe4d4f4ee802280",
    "#102": "c8a3604ddac28fe4b32bb7d7508370fab58277f1",
    "#106": "8eb563ed7c25863f60308fb816634cf9015d2405",
    "#111": "572d440d0386bc757165c4d3333b7e8793007f3f",
    "#114": "e5cb6f949c5e613d8a5f726d449870b12d1900fe",
    "#115": "0f5c24ff0f3b246f5328030d14bc11475573c5f7",
}


def assemble(inbox, output, source):
    head = subprocess.check_output(["git", "-c", f"safe.directory={ROOT.as_posix()}", "rev-parse", "HEAD"],
                                   cwd=ROOT, text=True).strip()
    check(head == source, "Wrong checkout")
    output.mkdir(parents=True, exist_ok=False)
    manifest = inbox / "builds.json"
    builds = json.loads(manifest.read_text(encoding="utf-8"))
    validate_manifest(builds)
    check(all(builds.values()), "Missing downloads")
    for key, row in builds.items():
        check(row["source"] == source, "Mixed sources")
        verify(inbox / (key + ".zip"), row)
    with ZipFile(inbox / "windows.zip") as outer:
        checksum, name = outer.read("SHA256SUMS").decode().strip().split()
        check(name == f"VisualData-0.1-{source[:12]}-windows-x64.zip", "Windows archive name")
        nested = outer.read(name)
        check(digest(nested) == checksum, "Inner Windows SHA-256")
        with ZipFile(BytesIO(nested)) as inner:
            inner.extractall(output / "Windows")
    with ZipFile(inbox / "web.zip") as web:
        web.extractall(output / "Web")
    for target in ("Windows", "Web"):
        validate(output / target, source, target)
    build(output / "Guide", manifest)
    for name in ("README.txt", "ACCEPTANCE.md", "preview.py", "Start-Web.cmd"):
        shutil.copyfile(Path(__file__).with_name(name), output / name)
    shutil.copyfile(ROOT / "web/serve.py", output / "serve.py")
    shutil.copyfile(ROOT / "LICENSE", output / "LICENSE.txt")
    meta = dict(inputs=INPUTS, source=source, built_utc=datetime.now(timezone.utc).isoformat(),
                packages=builds, windows_inner_sha256=checksum, status="Preview / manual acceptance pending")
    (output / "SOURCES.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print("Assembled owner preview", source)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inbox", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("source")
    assemble(**vars(parser.parse_args()))
