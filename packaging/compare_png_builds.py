"""Compare two Windows codec builds produced with the same interpreter and wheels."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

from vdcode_png_bundle import PLUGIN, PLUGIN_SHA256

DLL = "_internal/" + PLUGIN
LAUNCHER = "vdcode-codec.exe"
STDLIB = "_internal/base_library.zip"


def files(root):
    return {p.relative_to(root).as_posix(): p for p in root.rglob("*") if p.is_file()}


def members(path):
    with ZipFile(path) as z:
        return sorted((item.filename, sha256(z.read(item)).hexdigest()) for item in z.infolist())


def compare(reference, candidate):
    old, new = files(reference), files(candidate)
    check_plugin = old.get(DLL)
    if check_plugin is None or sha256(check_plugin.read_bytes()).hexdigest() != PLUGIN_SHA256:
        raise ValueError("Reference plugin differs from #110. Review the new upstream before excluding it.")
    if old.keys() - new.keys() != {DLL} or new.keys() - old.keys():
        raise ValueError(f"Unexpected file delta: removed {old.keys() - new.keys()}, added {new.keys() - old.keys()}")
    if not {LAUNCHER, STDLIB, "_internal/cv2/cv2.pyd"}.issubset(new):
        raise ValueError("Codec is incomplete")
    # PyInstaller can vary ZIP order and launcher metadata between builds.
    # Compare the stdlib bytecode by name and test the actual launcher separately.
    library = members(old[STDLIB])
    if not library or library != members(new[STDLIB]):
        raise ValueError("Python base library changed")
    for key in sorted(new.keys() - {LAUNCHER, STDLIB}):
        if old[key].read_bytes() != new[key].read_bytes():
            raise ValueError(f"Unexpected dependency change: {key}")
    totals = [sum(p.stat().st_size for p in group.values()) for group in (old, new)]
    return dict(removed=DLL, plugin_sha256=PLUGIN_SHA256, plugin_bytes=check_plugin.stat().st_size,
                reference_bytes=totals[0], candidate_bytes=totals[1], saved_bytes=totals[0] - totals[1],
                identical_files=len(new) - 2, identical_stdlib_members=len(library),
                launcher_sha256=[sha256(group[LAUNCHER].read_bytes()).hexdigest() for group in (old, new)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("reference", "candidate", "report"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    result = json.dumps(compare(args.reference, args.candidate), indent=2)
    print(result)
    with args.report.open("x", encoding="utf-8", newline="\n") as output:
        output.write(result + "\n")
