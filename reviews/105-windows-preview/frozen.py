"""#105 compare name lists, locate source and wheel notices, and check standalone text matches."""
from argparse import ArgumentParser
import json
from pathlib import Path
from zipfile import ZipFile

from compare import require, digest


PREFIXES = {
    "pyinstaller": ("PyInstaller",),
    "packaging": ("packaging",),
    "pefile": ("pefile", "ordlookup"),
    "pywin32-ctypes": ("win32ctypes",),
    "altgraph": ("altgraph",),
}


def names(path):
    text = path.read_text(encoding="utf-8")
    head, names = text.split("Contents of 'PYZ.pyz' (PYZ):\n")
    modules = [s.strip() for s in names.splitlines() if s.strip()]
    require(len(set(modules)) == len(modules), "Duplicate PYZ name")
    return head, modules


def check_inputs(folder, artifacts):
    for item in artifacts.values():
        file = folder / item["file"]
        require(file.parent == folder and file.stat().st_size == item["bytes"], "Wrong reference file")
        require(digest(file.read_bytes()) == item["sha256"], "Wrong reference hash")


def report(base, trial, upstream, windows, pins, pr="111"):
    before = names(base)
    after = names(trial)
    require(before == after, "Archive viewer listings differ")
    _, modules = after
    inv = json.loads((windows / "INVENTORY.json").read_bytes())
    require(inv["source"] == pins[pr]["source"], "Unexpected inventory")
    hashes = set(inv["files"].values())
    results = {}
    for name, roots in PREFIXES.items():
        ref = pins["frozen_references"][name]
        check_inputs(upstream, ref["artifacts"])
        group = sorted(s for s in modules if s.split(".")[0] in roots)
        require(group, "Missing group " + name)
        with ZipFile(upstream / ref["artifacts"]["wheel"]["file"]) as z:
            for module in group:
                path = module.replace(".", "/")
                require(path + ".py" in z.namelist() or path + "/__init__.py" in z.namelist(),
                        "No candidate wheel path for " + module)
            notices = {}
            for member in sorted(z.namelist()):
                if ".dist-info/" in member and Path(member).name.upper().startswith(("LICENSE", "COPYING")):
                    checksum = digest(z.read(member))
                    notices[member] = dict(sha256=checksum, exact_file_in_package=checksum in hashes)
            require(notices, "Missing wheel license " + name)
            results[name] = dict(module_names=group, wheel_notices=notices)
            if name == "pyinstaller":
                stub = "PyInstaller/bootloader/Windows-64bit-intel/run.exe"
                results[name]["reference_bootloader"] = dict(path=stub, sha256=digest(z.read(stub)))
    return dict(pyz_names=len(modules), groups=results,
                archive_list_sha256=digest(trial.read_bytes()),
                observation="Names only. No equality claim for compiled code or loader. Exact file hashes "
                            "cannot detect notice excerpts or combined texts.")


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    for arg in ("base", "trial", "upstream", "windows", "out"):
        cli.add_argument(arg, type=Path)
    cli.add_argument("--pr", choices=("111", "116"), default="111")
    args = cli.parse_args()
    refs = json.loads(Path(__file__).with_name("inputs.json").read_bytes())
    data = report(args.base, args.trial, args.upstream, args.windows, refs, args.pr)
    args.out.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf8", newline="\n")
    print("Matching archive names", data["pyz_names"])
    for group, item in data["groups"].items():
        print(group, len(item["module_names"]), "module names, exact notice matches",
              sum(n["exact_file_in_package"] for n in item["wheel_notices"].values()),
              "of", len(item["wheel_notices"]))
