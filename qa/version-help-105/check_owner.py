"""Check the exact #116 owner ZIP read-only. Never extract or patch an installation."""
import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile

SHA = "33f3fb9a4d0101f2967e216c4135500b46ddba51"
EXPECTED = "319c86f7696de0c695c8e9de9f388e8793f0b0b135a76b5c2f608b785addae6d"


def main(path):
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    if digest.hexdigest() != EXPECTED:
        raise ValueError("Expected the pinned #116 artifact")
    print("Owner ZIP", digest.hexdigest())
    with ZipFile(path) as z:
        if len(z.namelist()) != len(set(z.namelist())):
            raise ValueError("Duplicate ZIP member")
        builds = json.loads(z.read("Guide/builds.json"))
        for asset in ("Windows/VDCodePrompt.exe", "Web/index.html"):
            z.getinfo(asset)
            marker = Path(asset).with_name("SOURCE_COMMIT.txt").as_posix()
            data = z.read(marker)
            commit = data.decode("ascii").strip()
            listed = builds[asset.split("/")[0].lower()]["source"]
            print(asset, marker, commit, "marker_sha256", hashlib.sha256(data).hexdigest())
            print("Guide source", listed)
            if commit != SHA or listed != SHA:
                raise ValueError("Build provenance mismatch")
    print("PASS archive source markers and guide agree")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
