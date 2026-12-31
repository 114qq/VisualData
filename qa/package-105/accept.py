"""Run #116 acceptance on a verified extraction of the exact Windows + Web pair."""

import argparse
from pathlib import Path
import subprocess
import sys

from containers import check, digest, snapshot

OWNER = "33f3fb9a4d0101f2967e216c4135500b46ddba51"
WIN_TREE = "f10111b2d14b278afbc99e2f00fcab54673164ab1d8ac0d2e99f65ca05a5505c"
WEB_TREE = "bf1fbc7a27ac675160248b41f1c8f1e4c822ade3a1ad4870afa70d7efaac0a93"
GUIDE_INPUTS = {
    "windows.zip": "9df58168db0a0433832f18aba335ac45ea3635898df6cdcf887961963da736ff",
    "web.zip": "bb39b60fd4f1cf63c4e70982223507d99bb487e199cd81061e80c65ad646dd5f",
}


def startup_log_ok(data):
    # An exported Godot game can exit 0 even if its main script cannot load.
    return b"Godot Engine v" in data and b"ERROR:" not in data and b"FAIL:" not in data


def run(args):
    def git(*params):
        return subprocess.check_output(["git", "--no-optional-locks", *params],
                                       cwd=args.source).decode().strip()

    check(git("rev-parse", "HEAD") == OWNER and not git("status", "--porcelain"),
          "Expected clean #116 source checkout")
    check(snapshot(args.desktop)["tree_sha256"] == WIN_TREE, "Unexpected Windows files")
    check(snapshot(args.site)["tree_sha256"] == WEB_TREE, "Unexpected Web files")
    for name, expected in GUIDE_INPUTS.items():
        check(digest(args.guide_inputs / name) == expected, "Guide input changed")
    output = args.output
    output.mkdir()
    codec = args.desktop / "Windows/codec/vdcode-codec.exe"
    app = args.desktop / "Windows/VDCodePrompt.console.exe"
    python = [sys.executable, "-u", "-B"]
    jobs = {
        "start": [app, "--headless", "--quit-after", "8"],
        "launcher": python + ["ci/preview/check_launcher.py", args.site],
        "bridge": python + ["test_codec_bridge.py", "--codec-exe", codec],
        "cli": python + ["test_packaged_codec.py", "--exe", codec],
        "guide": python + ["launch/check.py", args.site / "Guide", output / "guide-check",
                           "chromium", "--chrome"],
        "sample": python + ["launch/verify_preview.py", "--source", ".",
                            "--windows", args.guide_inputs / "windows.zip",
                            "--web", args.guide_inputs / "web.zip", "--codec", codec,
                            "--output", output / "sample-check",
                            "--manifest", args.site / "Guide/builds.json"],
    }
    for engine in ("chromium", "firefox", "webkit"):
        jobs[engine] = python + ["web/browser_test.py", args.site / "Web", output / "results",
                                 engine, "--codec", codec]
        if engine == "chromium":
            jobs[engine].append("--chrome")

    failed = []
    print("Verified #116 sources, desktop, Web and original guide metadata inputs", flush=True)
    for name, cmd in jobs.items():
        path = output / (name + ".log")
        with path.open("xb") as log:
            code = subprocess.run(cmd, cwd=args.source, stdout=log, stderr=subprocess.STDOUT).returncode
        print(name, "exit=" + str(code), flush=True)
        if code:
            failed.append(name)
        elif name == "start" and not startup_log_ok(path.read_bytes()):
            print("Godot startup log missing engine banner or reporting errors", flush=True)
            failed.append("start.log")
    check(snapshot(args.desktop)["tree_sha256"] == WIN_TREE, "Windows files changed")
    check(snapshot(args.site)["tree_sha256"] == WEB_TREE, "Web files changed")
    check(not failed, "Failed checks: " + ", ".join(failed))
    print("PASS all nine commands and post-run byte checks")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("source", "desktop", "site", "guide_inputs", "output"):
        parser.add_argument(field, type=lambda value: Path(value).resolve())
    run(parser.parse_args())
