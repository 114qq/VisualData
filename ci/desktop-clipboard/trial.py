"""Read the pinned product clipboard in an independent disposable desktop process."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import zipfile

HERE = Path(__file__).resolve().parent
PIN = json.loads((HERE / "candidate.json").read_bytes())
WIN = os.name == "nt"
SYSTEM = "Windows" if WIN else "Linux"


def verify(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Unexpected digest for {path.name}")


def current_candidate():
    report = os.getenv("VD_INTEROP_MANIFEST")
    if not report:
        return PIN
    audited = json.loads(Path(report).read_bytes())
    if (audited["status"] != "passed" or audited["errors"] or not os.getenv("SOURCE_SHA")
            or audited["source_commit"] != os.environ["SOURCE_SHA"]):
        raise ValueError("Expected a passing audit for this checkout")
    return audited


def prepare(work, candidate):
    package = candidate["packages"][SYSTEM]
    if package["archive"] != PIN["packages"][SYSTEM]["archive"]:
        raise ValueError("Unexpected archive name")
    archive = Path("bundle", package["archive"]).resolve()
    verify(archive, package["package_sha256"])
    print(SYSTEM, candidate["source_commit"], "archive", package["package_sha256"], flush=True)
    if WIN:
        install = work / "app"
        with zipfile.ZipFile(archive) as z:
            z.extractall(install)
        binary = install / "VDCodePrompt.console.exe"
        original = install / "VDCodePrompt.pck"
        codec = install / "codec/vdcode-codec.exe"
    else:
        subprocess.run(["tar", "-xzf", archive, "-C", work], check=True)
        install = work / "VisualData-0.1-linux-x86_64"
        binary = install / "VisualData.x86_64"
        original = install / "VisualData.pck"
        codec = install / "codec/vdcode-codec"
        if (install / "COMMIT.txt").read_text().strip() != candidate["source_commit"]:
            raise ValueError("Wrong Linux commit")
    verify(codec, package["codec_sha256"])
    verify(original, package["pck_sha256"])
    original.rename(install / "Product.pck")
    driver = work / "driver"
    driver.mkdir()
    for item in ["classes.cfg", "project.godot", "pack.gd", "exchange.tscn"]:
        shutil.copy2(HERE.parent / "desktop-interop" / item, driver)
    shutil.copy2(HERE / "clipboard.gd", driver / "exchange.gd")
    # setup-godot's cache may omit the optional console launcher. Python
    # waits for the actual editor process and the pack is checked below.
    editor = Path.home() / "godot" / "Godot_v4.6.3-stable_win64.exe" if WIN else "godot"
    subprocess.run([editor, "--headless", "--path", driver, "--script", "res://pack.gd",
                    "--", original], check=True, timeout=60)
    if not original.is_file() or original.stat().st_size == 0:
        raise RuntimeError("Driver pack was not created")
    return binary


def read_clipboard(expected):
    # No trimming. Reject extra bytes. Never log unexpected clipboard contents.
    command = (["powershell.exe", "-NoProfile", "-NonInteractive", "-STA", "-Command",
                "[Console]::Out.Write((Get-Clipboard -Raw))"] if WIN else
               ["xclip", "-selection", "clipboard", "-out"])
    result = subprocess.run(command, capture_output=True, timeout=10)
    if result.returncode or result.stdout != expected:
        raise RuntimeError("External clipboard bytes differ or reader failed")


def wait_ready(app, path):
    end = time.monotonic() + 60
    while not path.exists():
        if app.poll() is not None or time.monotonic() >= end:
            raise RuntimeError(f"Application did not signal {path.name}")
        time.sleep(0.1)


def image_trial(app, inputs, work):
    wait_ready(app, work / "image.ready")
    owner = None
    try:
        if WIN:
            # Load an actual bitmap, without printing clipboard contents.
            code = """
                $ErrorActionPreference = 'Stop'
                Add-Type -AssemblyName System.Windows.Forms
                Add-Type -AssemblyName System.Drawing
                $image = [System.Windows.Forms.Clipboard]::GetImage()
                if (!$image) {exit 2}
                try {
                    if ($image.Width -ne 720 -or $image.Height -ne 900) {exit 3}
                } finally { $image.Dispose() }
            """
            reader = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive",
                                     "-STA", "-Command", code], capture_output=True, timeout=10)
            if reader.returncode:
                raise RuntimeError(f"Bitmap reader failed ({reader.returncode})")
            print("PASS Windows independent 720x900 bitmap read", flush=True)
        else:
            png = inputs / "binary.png"
            owner = subprocess.Popen(["xclip", "-selection", "clipboard", "-target", "image/png",
                                      "-quiet", "-in", png], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            for _ in range(30):
                time.sleep(0.1)
                check = subprocess.run(["xclip", "-selection", "clipboard", "-target", "image/png",
                                        "-out"], capture_output=True, timeout=5)
                if check.returncode == 0 and check.stdout == png.read_bytes():
                    break
            else:
                raise RuntimeError("Could not serve the expected PNG")
            print("PASS Linux external PNG selection ready", flush=True)
        (work / "image.ok").touch()
        if app.wait(timeout=45) != 0:
            raise RuntimeError("Application failed")
    finally:
        if owner:
            if owner.poll() is None:
                owner.terminate()
            owner.wait(timeout=5)


def exercise(binary, inputs, work, log, candidate):
    env = os.environ.copy()
    for key in ["VDCODE_PYTHON", "PYTHONPATH", "PYTHONHOME"]:
        env.pop(key, None)
    env["VD_CLIPBOARD_TRIAL"] = "synthetic-on-disposable-runner"
    # Keep the real Win32 display server for clipboard events. The hosted
    # desktop does not need a GPU to run this non-visual assertion.
    graphics = (["--display-driver", "windows", "--rendering-driver", "dummy"] if WIN else
                ["--display-driver", "x11", "--rendering-driver", "opengl3"])
    command = [binary, "--audio-driver", "Dummy", *graphics,
               "--", inputs, work, candidate["packages"][SYSTEM]["pck_sha256"]]
    with log.open("wb") as stream, subprocess.Popen(
            command, env=env, cwd=binary.parent, stdout=stream, stderr=subprocess.STDOUT) as app:
        try:
            for name, raw in [("binary", bytes.fromhex("00ff800d0a4100")), ("empty", b"")]:
                wait_ready(app, work / (name + ".ready"))
                digest = hashlib.sha256(raw).hexdigest()
                read_clipboard(digest.encode("ascii"))
                print("PASS", SYSTEM, name, "64 exact bytes", digest, flush=True)
                (work / (name + ".ok")).touch()
            image_trial(app, inputs, work)
        finally:
            if app.poll() is None:
                app.kill()
    text = log.read_text(encoding="utf-8", errors="replace")
    if ("Clipboard trial completed" not in text or "PASS Paste recovered" not in text
            or "FAIL " in text or "ERROR:" in text):
        raise RuntimeError("Missing completion marker or engine error")


def main():
    if os.getenv("GITHUB_ACTIONS") != "true" or os.getenv("VD_HOSTED_ENV") != "github-hosted":
        raise SystemExit("This trial requires a disposable GitHub-hosted runner")
    candidate = current_candidate()
    inputs = Path("incoming").resolve()
    for name, digest in PIN["cards"].items():
        verify(inputs / (name + ".png"), digest)
    if (inputs / "binary.bin").read_bytes() != bytes.fromhex("00ff800d0a4100"):
        raise ValueError("Unexpected fixture bytes")
    log = Path("clipboard-app.log").resolve()
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        binary = prepare(work, candidate)
        try:
            exercise(binary, inputs, work, log, candidate)
        finally:
            if log.exists():
                print(log.read_text(encoding="utf-8", errors="replace"))


if __name__ == "__main__":
    main()
