"""Build a static, single-threaded Godot Web candidate without editing the desktop project."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
DESKTOP = HERE.parent / "godot/VDCodePrompt"


def invoke(engine, project, *args):
    result = subprocess.run([engine, "--headless", "--path", str(project), *map(str, args)],
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=360)
    log = result.stdout.decode("utf-8", errors="replace")
    if result.returncode or any(x in log for x in ("ERROR:", "FAIL:")):
        print(log)
        raise RuntimeError(f"Godot {args} exited {result.returncode} or logged an error")
    print(log if "--script" in args else log.splitlines()[0], *args, flush=True)


def build(engine, output, test):
    output.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(prefix="vd96-") as td:
        project = Path(td) / "project"
        shutil.copytree(HERE / "godot", project, ignore=shutil.ignore_patterns(".godot", "*.uid"))
        for script in (DESKTOP / "scripts").glob("*.gd"):
            if (project / "scripts" / script.name).exists():
                raise RuntimeError(f"Refusing to shadow {script.name}")
            shutil.copy2(script, project / "scripts")
        shutil.copytree(DESKTOP / "i18n", project / "i18n")
        shutil.copyfile(HERE / "shell.html", project / "shell.html")
        invoke(engine, project, "--editor", "--import", "--quit")
        if test:
            for suite in ["codec_native", "image_native", "native_backend", "parity_native"]:
                invoke(engine, project, "--script", f"res://tests/test_m001_{suite}.gd")
        invoke(engine, project, "--export-release", "Web Release", output / "index.html")

    if not (output / "index.service.worker.js").is_file():
        raise RuntimeError("PWA export missing")
    for asset in (HERE / "static").iterdir():
        shutil.copy2(asset, output)
    # Bind the worker to all deployed bytes including the shell and the WASM.
    # Never precache blob URLs, imported PNGs or downloaded user files.
    assets = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(output.iterdir())
              if f.is_file() and f.name != "index.service.worker.js"}
    template = (HERE / "worker.js").read_text(encoding="utf-8")
    version = hashlib.sha256((template + json.dumps(assets)).encode()).hexdigest()
    script = template.replace("__REVISION__", version).replace("__FILES__", json.dumps(list(assets)))
    (output / "index.service.worker.js").write_text(script, encoding="utf-8", newline="\n")
    total = compressed = 0
    for f in sorted(output.iterdir()):
        data = f.read_bytes()
        total += len(data)
        zipped = len(gzip.compress(data, compresslevel=6, mtime=0))
        compressed += zipped
        print(f.name, len(data), zipped, hashlib.sha256(data).hexdigest())
    print("Static bytes", total, "gzip-6", compressed, "revision", version)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--godot", default="godot")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--test", action="store_true", help="Run the native suites with parity fixtures")
    args = parser.parse_args()
    build(args.godot, args.output.resolve(), args.test)
