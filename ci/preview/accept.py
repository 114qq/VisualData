"""Run owner acceptance tests against the extracted package and record the evidence."""
import argparse
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys

from notices import ROOT, fingerprint, validate


def accept(inbox, owner):
    source = json.loads((owner / "SOURCES.json").read_text(encoding="utf8"))["source"]
    qa = owner / "QA"
    qa.mkdir()
    codec = owner / "Windows/codec/vdcode-codec.exe"
    commands = []
    checks = [
        ("launcher", ["ci/preview/check_launcher.py", owner]),
        ("bridge", ["test_codec_bridge.py", "--codec-exe", codec]),
        ("sample", ["launch/verify_preview.py", "--source", ".", "--windows", inbox / "windows.zip",
                    "--web", inbox / "web.zip", "--codec", codec, "--output", "sample-check",
                    "--manifest", inbox / "builds.json"]),
        ("guide", ["launch/check.py", owner / "Guide", "guide-check", "chromium", "--chrome"]),
        ("exchange", ["web/browser_test.py", owner / "Web", "exchange-check", "chromium",
                      "--chrome", "--codec", codec]),
    ]
    for label, args in checks:
        result = subprocess.run([sys.executable, "-B", *args], cwd=ROOT, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
        (qa / (label + ".log")).write_text(result.stdout, encoding="utf-8")
        print(result.stdout, flush=True)
        commands.append(dict(command="python -B " + " ".join(map(str, args)), exit_code=result.returncode))
        result.check_returncode()
    for tag in ("chromium", "chromium-mobile"):
        report = ROOT / "exchange-check" / tag / "result.json"
        if json.loads(report.read_text(encoding="utf-8"))["status"] != "passed":
            raise RuntimeError("Incomplete browser run")
        shutil.copyfile(report, qa / (tag + ".json"))
    for target in ("Windows", "Web"):
        validate(owner / target, source, target)
    manifest = dict(task="P0 #105 Windows and Web owner preview", base_commit=source,
                    status="executed-with-artifacts", agent="Codex / GitHub Actions",
                    environment=dict(platform=platform.platform(), python=platform.python_version()),
                    commands=commands, artifacts=[dict(path="QA/" + k, sha256=v)
                                                  for k, v in fingerprint(qa).items()],
                    limitations=["Software checks only. Narrow viewport is emulation.",
                                 "Browser chooser with dispatched cancel event. Native dialog untested.",
                                 "Owner acceptance, physical phones and redistribution review pending."])
    (qa / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    hashes = fingerprint(owner)
    lines = [f"{value}  {key}" for key, value in hashes.items() if key != "SHA256SUMS"]
    (owner / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("Owner preview", source, len(lines), "file hashes")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("inbox", type=Path)
    cli.add_argument("owner", type=Path)
    accept(**vars(cli.parse_args()))
