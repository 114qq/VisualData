"""Compare two temporary copies of the exact #106 Windows codec on the #106 PNG corpus."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile

from audit import ARCHIVE
from references import check, sha, verify

WEB_ZIP = "531797e48d1d9b551fa0e8734fc6db812978ca31be611e5d07548ecb2655ecbb"
PLUGIN = "_internal/cv2/opencv_videoio_ffmpeg510_64.dll"
# Byte-for-byte fixtures from web/browser_test.py at #106. Compare to actual Web cards.
CASES = {
    "empty": b"",
    "binary": bytes.fromhex("00 ff 80 0d 0a 41 00"),
    "bom-mixed": b"\xef\xbb\xbf" + "中文\r\nline two\n日本語\r\n".encode(),
    "max": bytes((i * 37 + 11) % 256 for i in range(3313)),
}
INVALID = ("profile", "damage", "invalid", "empty", "dimensions", "oversize")


def run_codec(exe, source, dest, operation, reject=False):
    flag = "--input" if operation == "encode" else "--image"
    check(not dest.exists(), "Unexpected existing output")
    env = dict(os.environ, PATH=os.environ["SystemRoot"] + r"\System32")
    env.pop("OPENCV_VIDEOIO_PLUGIN_PATH", None)
    result = subprocess.run([exe, operation, flag, source, "--output", dest], cwd=exe.parent,
                            capture_output=True, timeout=60, env=env)
    if reject:
        check(result.returncode == 1 and not dest.exists(), f"Failed rejection: {source.name}")
        message = json.loads(result.stderr.splitlines()[-1])
        check(message["status"] == "failure" and message["reason"], "Missing diagnostic")
        return message["reason"]
    check(result.returncode == 0 and dest.is_file(), f"{operation} failed: {source.name}")
    return dest.read_bytes()


def exercise(folder, web):
    exe = folder / "vdcode-codec.exe"
    valid, rejected = {}, {}
    for case, expected in CASES.items():
        source = folder / (case + ".bin")
        source.write_bytes(expected)
        png = folder / ("created-" + case + ".png")
        generated = run_codec(exe, source, png, "encode")
        saved = folder / ("saved-" + case + ".bin")
        check(run_codec(exe, png, saved, "decode") == expected, "Local round trip failed")
        data = web.read(f"evidence/chromium/web-{case}.png")
        card = folder / ("web-" + case + ".png")
        card.write_bytes(data)
        recovered = folder / ("from-web-" + case + ".bin")
        check(run_codec(exe, card, recovered, "decode") == expected, "Web exchange failed")
        valid[case] = dict(bytes=len(expected), payload=sha(expected), created_png=sha(generated),
                           web_png=sha(data))
    for case in INVALID:
        source = folder / (case + ".png")
        source.write_bytes(web.read("evidence/chromium/" + source.name))
        rejected[case] = run_codec(exe, source, folder / (case + ".out"), "decode", True)
    huge = folder / "3314.bin"
    huge.write_bytes(b"x" * 3314)
    rejected["3314"] = run_codec(exe, huge, folder / "3314.png", "encode", True)
    return dict(valid=valid, rejected=rejected)


def compare(owner, corpus, output):
    verify(owner, ARCHIVE, 359508875)
    verify(corpus, WEB_ZIP, 548116)
    report = dict(owner=ARCHIVE, chromium_corpus=WEB_ZIP, omitted=PLUGIN, runs={})
    with ZipFile(owner) as package, ZipFile(corpus) as web:
        files = {s.removeprefix("Windows/codec/"): s for s in package.namelist()
                 if s.startswith("Windows/codec/") and not s.endswith("/")}
        check(PLUGIN in files, "Expected video plugin missing")
        report["plugin_sha256"] = sha(package.read(files[PLUGIN]))
        for mode in ("original", "omit_plugin"):
            with tempfile.TemporaryDirectory(prefix="png105-") as tmp:
                root = Path(tmp)
                size, count = 0, 0
                for name, key in files.items():
                    if mode == "omit_plugin" and name == PLUGIN:
                        continue
                    dest = root / name
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    size += dest.write_bytes(package.read(key))
                    count += 1
                check((root / PLUGIN).exists() == (mode == "original"), "Bad experiment copy")
                result = exercise(root, web)
                report["runs"][mode] = dict(files=count, bytes=size, results=result)
                print(mode, count, "files", size, "bytes", len(result["valid"]), "positive",
                      len(result["rejected"]), "rejections", flush=True)
    full, trial = report["runs"].values()
    report["difference_bytes"] = full["bytes"] - trial["bytes"]
    report["identical_results"] = full["results"] == trial["results"]
    with output.open("x", encoding="utf8", newline="\n") as f:
        f.write(json.dumps(report, indent=2, sort_keys=True) + "\n")
    check(report["identical_results"], "Different PNG bytes, recovered data or diagnostics")
    print("Same measured results. Uncompressed byte difference", report["difference_bytes"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("owner", "corpus", "output"):
        parser.add_argument(key, type=Path)
    compare(**vars(parser.parse_args()))
