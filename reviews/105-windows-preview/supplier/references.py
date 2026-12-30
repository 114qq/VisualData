"""Collect #112 reference byte hashes locally. Never import or run code from an archive."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
RECIPE = "ef292820118e9f5af37840aecc494bd6c58aa3c5e49776d088d5c5de152c1d79"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def checked(path, expected):
    data = path.read_bytes()
    check(sha256(data).hexdigest() == expected, path.name)
    return data


def collect(references, wheels, tools, recipe):
    index = json.loads(checked(references, "ac8f8e387bbc156cb82716c9abde36e4a93702a2473fcfec333aeac415dbd899"))
    inputs = json.loads(checked(HERE.parent / "inputs.json",
                                "e5b1002c931b8e5412fae37459c548504a42bb565cfe63fbe2dbb7b1235266f6"))
    candidates = {}
    for ref in index["packages"]:
        file = ref["file"]
        path = wheels / file
        check(len(checked(path, ref["sha256"])) == ref["size"], file)
        candidates[file] = ref["sha256"]
    frozen = inputs["frozen_references"]
    for name, project in frozen.items():
        for ref in project["artifacts"].values():
            check(len(checked(tools / ref["file"], ref["sha256"])) == ref["bytes"], name)
    wheel = frozen["pyinstaller"]["artifacts"]["wheel"]
    member_hashes = {}
    with ZipFile(tools / wheel["file"]) as z:
        hooks = ["inspect", "multiprocessing", "pkgutil", "setuptools"]
        files = [f"PyInstaller/hooks/rthooks/pyi_rth_{h}.py" for h in hooks]
        files += ["PyInstaller/bootloader/Windows-64bit-intel/run.exe",
                  "pyinstaller-6.22.3.dist-info/licenses/COPYING.txt"]
        for member in files:
            member_hashes[member] = sha256(z.read(member)).hexdigest()
    raw = checked(recipe, RECIPE)
    tokens = ["libffi-3.4.4", "openssl-bin-3.0.13"]
    for value in tokens:
        check(any(b"set binaries=" in line and line.rstrip().endswith(value.encode())
                  for line in raw.splitlines()), value)
    return {
        "reference_only": True,
        "matched_archive_digests": candidates,
        "frozen_wheels_and_sources_rechecked": sorted(frozen),
        "pyinstaller_reference": {"wheel_sha256": wheel["sha256"], "members": member_hashes},
        "cpython_recipe": {
            "url": "https://github.com/python/cpython/blob/v3.11.9/PCbuild/get_externals.bat",
            "sha256": RECIPE, "bytes": len(raw), "binary_leads": tokens
        },
        "godot_template_archive_from_prior_audit": index["templates"]
    }


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for name in ("references", "wheels", "tools", "recipe"):
        parser.add_argument(name, type=Path)
    print(json.dumps(collect(**vars(parser.parse_args())), sort_keys=True, indent=2))
