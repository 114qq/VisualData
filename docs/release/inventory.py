"""Verify immutable #116 + #112 inputs and describe the mapped subset offline."""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

SOURCE = "33f3fb9a4d0101f2967e216c4135500b46ddba51"
BUNDLE = "319c86f7696de0c695c8e9de9f388e8793f0b0b135a76b5c2f608b785addae6d"
MAPPING = "34bf21d950f64e790901906dc746e5d1ed39d229f5116f27c7961152584e1e4d"
ONLY_IN_106 = "Windows/codec/_internal/cv2/opencv_videoio_ffmpeg510_64.dll"


def sha256(stream):
    h = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        h.update(chunk)
    return h.hexdigest()


def verify_files(archive):
    names = archive.namelist()
    sums = archive.read("SHA256SUMS").decode("utf-8").splitlines()
    expected = {}
    for line in sums:
        digest, path = line.split("  ", 1)
        if path in expected or path == "SHA256SUMS":
            raise ValueError("invalid or duplicate manifest path")
        expected[path] = digest
    if len(names) != len(set(names)) or set(names) != set(expected) | {"SHA256SUMS"}:
        raise ValueError("archive membership mismatch")
    for path, digest in expected.items():
        with archive.open(path) as f:
            if sha256(f) != digest:
                raise ValueError("member checksum mismatch")
    if json.loads(archive.read("SOURCES.json"))["source"] != SOURCE:
        raise ValueError("source mismatch")
    return expected


def mapped(rows, verified):
    files = {}
    seen = set()
    for row in rows:
        path = row["path"]
        if path in seen or row["status"] != "BLOCKED":
            raise ValueError("duplicate path or changed review status")
        seen.add(path)
        if path == ONLY_IN_106:
            if row["sha256_116"] != "ABSENT" or path in verified:
                raise ValueError("absence mismatch")
            continue
        if path not in verified or verified[path] != row["sha256_116"]:
            raise ValueError("mapping mismatch")
        files[path] = row["group"]
    if ONLY_IN_106 not in seen or len(files) != 154:
        raise ValueError("mapping coverage mismatch")
    return files


def component(kind, ref, name, digest, properties):
    return {
        "type": kind, "bom-ref": ref, "name": name,
        "hashes": [{"alg": "SHA-256", "content": digest}],
        "properties": [{"name": "visualdata:" + key, "value": value}
                       for key, value in properties.items()],
    }


def generate(bundle, mapping):
    with bundle.open("rb") as f:
        if sha256(f) != BUNDLE:
            raise ValueError("unexpected #116 archive")
        f.seek(0)
        with ZipFile(f) as archive:
            verified = verify_files(archive)
    data = mapping.read_bytes()
    if hashlib.sha256(data).hexdigest() != MAPPING:
        raise ValueError("unexpected #112 mapping")
    files = mapped(csv.DictReader(io.StringIO(data.decode("utf-8"))), verified)
    root = component("application", "owner-116", "VDCode owner preview", BUNDLE, {
        "source": SOURCE, "mapping-sha256": MAPPING, "review": "BLOCKED",
        "scope": "#112 mapped files present in #116 only",
    })
    root["version"] = "0.1 Preview"
    return {
        "bomFormat": "CycloneDX", "specVersion": "1.6", "version": 1,
        "metadata": {"component": root},
        "components": [
            component("file", f"file-{i:03d}", path, verified[path],
                      {"group": files[path], "review": "BLOCKED"})
            for i, path in enumerate(sorted(files), 1)
        ],
        "compositions": [{"aggregate": "incomplete", "assemblies": ["owner-116"]}],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("bundle", "mapping", "output"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    document = generate(args.bundle, args.mapping)
    data = (json.dumps(document, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    with args.output.open("xb") as f:
        f.write(data)
    print("Verified #116 archive and source, SHA256SUMS and #112 mapping")
    print(len(document["components"]), "mapped files included, 1 absent, 155 BLOCKED")
    print("CycloneDX 1.6 incomplete", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
