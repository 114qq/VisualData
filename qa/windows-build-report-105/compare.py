"""Compare two local packaging-study dist directories using their real ZIPs."""
import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "packaging"))
from verify_windows_archives import CODEC, DESKTOP, PACKAGES, inventory, report


def main(first, second, source):
    manifests = []
    summaries = []
    for folder in (first, second):
        path = folder / "BUILD-MANIFEST.json"
        summaries.append(report(path, source))
        manifests.append(json.loads(path.read_bytes()))
        print("manifest sha256", hashlib.sha256(path.read_bytes()).hexdigest())
    if manifests[0]["variants"] != manifests[1]["variants"] or summaries[0] != summaries[1]:
        raise ValueError("inventory or size report drift")
    print("PASS identical source inventories and size reports after checking all ZIPs")
    variants = {row["name"]: inventory(row) for row in manifests[0]["variants"]}
    shared = {key for key, item in variants[CODEC].items() if variants[DESKTOP].get(key) == item}
    for name, roots in PACKAGES.items():
        with ZipFile(first / name) as a, ZipFile(second / name) as b:
            if a.namelist() != b.namelist():
                raise ValueError(f"member order drift in {name}")
            changes = 0
            for left, right in zip(a.infolist(), b.infolist()):
                if left.compress_size != right.compress_size:
                    raise ValueError(f"compressed member size drift in {name}")
                if left.date_time != right.date_time:
                    if not left.is_dir():
                        raise ValueError(f"file timestamp drift in {name}")
                    changes += 1
            print(name, "directory timestamp differences", changes)
            if len(roots) > 1:
                for root in roots:
                    size = sum(b.getinfo(f"{root}/{key}").compress_size for key in shared)
                    print(root, len(shared), "shared members, compressed data bytes", size)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
