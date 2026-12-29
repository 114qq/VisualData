"""Collect distribution text from the checkout, build engine and Windows Python."""
import argparse
from hashlib import sha256
from importlib.metadata import distributions
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
NAME = "INVENTORY.json"


def fingerprint(root):
    files = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError("Unexpected symlink in artifact")
        if path.is_file() and path != root / NAME:
            files[path.relative_to(root).as_posix()] = sha256(path.read_bytes()).hexdigest()
    return files


def validate(root, source, target):
    report = json.loads((root / NAME).read_text(encoding="utf-8"))
    if report["source"] != source or report["target"] != target:
        raise ValueError("Inventory provenance mismatch")
    if (root / "SOURCE_COMMIT.txt").read_text(encoding="ascii").strip() != source:
        raise ValueError("Unexpected embedded source")
    if report["files"] != fingerprint(root):
        raise ValueError("File mismatch against package inventory")
    if (root / "LICENSE.txt").read_bytes() != (ROOT / "LICENSE").read_bytes():
        raise ValueError("Project license differs from source")
    if not report["blockers"] or (root / "GODOT-NOTICES.txt").stat().st_size < 1000:
        raise ValueError("Missing release cautions or engine text")
    print(target, "verified files (excluding inventory itself)", len(report["files"]))


def collect(godot, target, dest, source):
    actual = subprocess.check_output(["git", "-c", f"safe.directory={ROOT.as_posix()}", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    if source != actual:
        raise ValueError(f"Checkout mismatch {actual}")
    dest = dest.resolve(strict=True)
    shutil.copyfile(ROOT / "LICENSE", dest / "LICENSE.txt")
    (dest / "SOURCE_COMMIT.txt").write_text(source + "\n", encoding="ascii", newline="\n")
    project = ROOT / "ci/desktop-interop"
    subprocess.run([godot, "--headless", "--path", str(project), "--script", "res://notices.gd",
                    "--", str(dest / "GODOT-NOTICES.txt")], check=True, timeout=90)
    blockers = [
        "Reconcile Godot editor notices with the shipped export template and linked libraries.",
        "Review contributor provenance and confirm all third-party terms before redistribution.",
    ]
    notes = [
        "VisualData 0.1 / VDCode — OWNER PREVIEW ONLY. No distribution clearance.",
        "Project license: LICENSE.txt (Apache-2.0). Source and modifications for #105:",
        "https://github.com/114qq/VisualData/commit/" + source,
        "Engine terms, credits and third-party texts: GODOT-NOTICES.txt",
        "https://godotengine.org/license/",
        "File SHA-256 inventory: INVENTORY.json. Inventory excludes itself.",
    ]
    if target == "Windows":
        shutil.copyfile(Path(sys.base_prefix) / "LICENSE.txt", dest / "PYTHON-LICENSE.txt")
        build_packages = sorted(f"{d.name}=={d.version}" for d in distributions() if d.name)
        (dest / "BUILD-ENVIRONMENT.txt").write_text(
            "Build environment only. See INVENTORY.json for shipped files.\n"
            + platform.python_version() + "\n" + "\n".join(build_packages) + "\n", encoding="utf-8")
        embedded = [p.relative_to(dest).as_posix() for p in sorted((dest / "codec").rglob("*")) if p.is_file()
                    and any(word in p.name.lower() for word in ("license", "copyright", "copying", "notice"))]
        notes.extend(["Python terms: PYTHON-LICENSE.txt",
                      "Included dependency notices retained in place:", *embedded])
        blockers.extend([
            "Review the exact OpenCV/FFmpeg DLL configuration, corresponding source and relinking terms.",
            "Check bundled NumPy/GCC, Pillow codecs, OpenSSL, libffi and Windows runtime redistributables.",
            "Reconcile each frozen module and runtime with its upstream notices and build provenance.",
        ])
    notes.extend(["", "RELEASE BLOCKERS / 正式分发前需核实", *blockers])
    (dest / "DISTRIBUTION.txt").write_text("\n".join(notes) + "\n", encoding="utf-8")
    report = dict(source=source, target=target, blockers=blockers, files=fingerprint(dest))
    (dest / NAME).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    validate(dest, source, target)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("godot")
    cli.add_argument("target", choices=("Windows", "Web"))
    cli.add_argument("dest", type=Path)
    cli.add_argument("source")
    collect(**vars(cli.parse_args()))
