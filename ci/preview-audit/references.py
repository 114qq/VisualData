"""Fetch optional upstream references for the #106 audit. Never install a wheel."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
REFS = json.loads((ROOT / "references.json").read_bytes())
TEMPLATES = ("windows_release_x86_64.exe", "windows_release_x86_64_console.exe",
             "web_nothreads_release.zip")


def check(value, message):
    if not value:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify(path, digest, size):
    check(path.stat().st_size == size, f"Size mismatch: {path.name}")
    h = hashlib.sha256()
    with path.open("rb") as reader:
        for chunk in iter(lambda: reader.read(1024 * 1024), b""):
            h.update(chunk)
    check(h.hexdigest() == digest, f"SHA-256 mismatch: {path.name}")


def verified(folder, entry):
    path = folder / entry["file"]
    verify(path, entry["sha256"], entry["size"])
    return path


def fetch(folder, entry):
    path = folder / entry["file"]
    if not path.exists():
        subprocess.run(["curl.exe", "--fail", "--silent", "--show-error", "--location",
                        "--proto", "=https", "--retry", "3", "--connect-timeout", "30",
                        "-o", path, entry["url"]], check=True, timeout=600)
    verified(folder, entry)
    print(path.name, entry["sha256"], flush=True)


def prepare(folder):
    folder.mkdir(parents=True, exist_ok=True)
    for ref in [*REFS["packages"], REFS["editor"], REFS["templates"]]:
        fetch(folder, ref)
    with ZipFile(verified(folder, REFS["editor"])) as z:
        for name in ("Godot_v4.6.3-stable_win64.exe", "Godot_v4.6.3-stable_win64_console.exe"):
            (folder / name).write_bytes(z.read(name))


def templates(folder, installed):
    if installed:
        return {name: (installed / name).read_bytes() for name in TEMPLATES}
    with ZipFile(verified(folder, REFS["templates"])) as z:
        return {name: z.read("templates/" + name) for name in TEMPLATES}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    prepare(parser.parse_args().folder.resolve())
