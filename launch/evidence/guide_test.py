"""Run the documented stdlib server on a free loopback port and stop it before reading."""
from hashlib import sha256
from pathlib import Path
from socket import socket
import subprocess
import sys
import time
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

export, asset = map(Path, sys.argv[1:])
with socket() as sock:
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
url = f"http://127.0.0.1:{port}/"
with subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"],
                      cwd=export, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as proc:
    try:
        for _ in range(50):
            try:
                with urlopen(url, timeout=1) as response:
                    assert response.read() == (export / "index.html").read_bytes()
                break
            except OSError:
                time.sleep(.1)
        assert proc.poll() is None
        with sync_playwright() as pw:
            b = pw.chromium.launch(channel="chrome", args=["--enable-unsafe-swiftshader"])
            page = b.new_page(locale="en")
            page.goto(url)
            page.wait_for_selector("body[data-ready=true]")
            page.get_by_text("Offline ready", exact=True).wait_for()
            print(b.version, "cache ready via python -m http.server PORT --bind 127.0.0.1")
            proc.terminate()
            proc.wait(timeout=10)
            page.reload()
            page.wait_for_selector("body[data-ready=true]")
            page.locator("#read").click()
            with page.expect_file_chooser() as choice:
                page.locator("#open").click()
            choice.value.set_files(asset / "hello.png")
            page.wait_for_selector("#bytes:enabled")
            with page.expect_download() as download:
                page.locator("#bytes").click()
            result = download.value.path().read_bytes()
            assert result == (asset / "hello.txt").read_bytes() == b"Hello, VDCode!"
            print("after stopping server, reload and read matched", len(result), sha256(result).hexdigest())
            b.close()
    finally:
        if proc.poll() is None:
            proc.terminate()
