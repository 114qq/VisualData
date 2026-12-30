"""#105 test the exact PowerShell commands on trusted local #116 inputs. No browser or UI automation."""
from argparse import ArgumentParser
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from urllib.request import urlopen

VERIFY = Path(__file__).with_name("Verify-Owner.ps1")
INDEX = "d732b7cef5e9d8b408bb40d77f74682ba5bc441904bd2c3ea3ad329a87b07ab8"
COMMAND = "import preview; preview.launch(preview.ROOT / 'Web', 0, False)"


def require(ok, why):
    if not ok:
        raise ValueError(why)


def verify(shell, archive, target, marker, reject=False):
    args = [shell, "-NoProfile", "-NonInteractive", "-File", VERIFY, "-Zip", archive]
    if target is not None:
        args += ["-ExtractTo", target]
    # Start each shell with its own module path, even under Python launched by a different PowerShell.
    env = {k: v for k, v in os.environ.items() if k.upper() != "PSMODULEPATH"}
    job = subprocess.run(args, capture_output=True, timeout=150, env=env)
    require(bool(job.returncode) == reject and marker.encode() in job.stdout + job.stderr, "Unexpected " + marker)
    print(shell, "exit", job.returncode, marker, flush=True)


def read(url, folder):
    for name in ("INVENTORY.json", "index.pck"):
        with urlopen(url + name, timeout=6) as response:
            require(response.read() == (folder / "Web" / name).read_bytes(), "Wrong HTTP payload")


def paired(folders, first, tmp):
    jobs, urls = [], []
    try:
        for i, folder in enumerate(folders):
            output = tmp / f"url-{first}-{i}.txt"
            start = time.monotonic()
            with output.open("xb") as log:
                jobs.append(subprocess.Popen([sys.executable, "-B", "-c", COMMAND], cwd=folder,
                                             stdout=log, stderr=subprocess.DEVNULL))
            while not output.read_bytes().endswith(b"\n"):
                require(jobs[-1].poll() is None and time.monotonic() - start < 30, "No listener")
                time.sleep(0.02)
            url = output.read_text().strip()
            require(url.startswith("http://127.0.0.1:") and url.endswith("/")
                    and url.split(":")[-1][:-1].isdigit(), "Expected loopback port")
            read(url, folder)
            urls.append(url)
            print("Ready with HTTP inventory and PCK", i, round((time.monotonic() - start) * 1000), "ms")
        require(urls[0] != urls[1], "Shared port")
        jobs[first].terminate()
        jobs[first].wait(timeout=10)
        read(urls[1-first], folders[1-first])
        print("Two ports, terminated child", first, "surviving HTTP payloads verified")
    finally:
        for job in jobs:
            if job.poll() is None:
                job.terminate()
                job.wait(timeout=10)


def run(archive, a, b):
    require(a.resolve() != b.resolve(), "Two different extraction directories needed")
    for folder in (a, b):
        index = (folder / "SHA256SUMS").read_bytes()
        require(sha256(index).hexdigest() == INDEX, "Wrong #116 index")
        for line in index.decode().splitlines():
            require(sha256((folder / line[66:]).read_bytes()).hexdigest() == line[:64], "Changed copy")
    with TemporaryDirectory() as temp:
        root = Path(temp)
        bad = root / "wrong bytes.zip"
        with bad.open("xb") as f:
            f.truncate(318342138)
        small = root / "small.zip"
        small.write_bytes(b"test")
        sentinel = root / "keep.txt"
        sentinel.write_text("keep")
        for shell in ("powershell.exe", "pwsh.exe"):
            verify(shell, archive, None, "Verified #116 ZIP")
            verify(shell, small, root / "unused", "Wrong ZIP size", True)
            verify(shell, bad, root / "unused", "Wrong ZIP SHA-256", True)
            verify(shell, archive, root, "Destination already exists", True)
            require(not (root / "unused").exists() and sentinel.read_text() == "keep", "Write on refusal")
        for first in (0, 1):
            paired((a, b), first, root)
    print("PASS checksum controls and listener isolation only. Human acceptance pending.")


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    for name in ("archive", "a", "b"):
        cli.add_argument(name, type=Path)
    run(**vars(cli.parse_args()))
