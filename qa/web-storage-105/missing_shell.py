"""Run three online fallbacks when an optional offline shell URL returns 404."""

import argparse
from pathlib import Path
import shutil
import sys
import tempfile
import threading
import time

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "web"))
from browser_test import TEXT, generate, read_input, reference_read, require
from serve import server


def exercise(pw, engine, http, output, codec):
    options = {}
    if engine == "chromium":
        options = {"channel": "chrome", "args": ["--enable-unsafe-swiftshader"]}
    elif engine == "firefox":
        options = {"firefox_user_prefs": {
            "webgl.force-enabled": True,
            "webgl.enable-webgl2": True,
            "webgl.disable-fail-if-major-performance-caveat": True,
        }}
    with getattr(pw, engine).launch(**options) as browser, browser.new_context(locale="en") as ctx:
        print(engine, browser.version)
        page = ctx.new_page()
        mark = len(http.deliveries)
        start = time.monotonic()
        page.goto(f"http://127.0.0.1:{http.server_port}/")
        page.wait_for_selector("body[data-ready=true]", timeout=95000)
        elapsed = round(1000 * (time.monotonic() - start))
        paths = [item[0] for item in http.deliveries[mark:]]
        require("/index.service.worker.js" in paths, "Worker request missing")
        require(not page.evaluate("() => !!navigator.serviceWorker.controller"), "Unexpected controller")
        label = page.locator("#offline").inner_text()
        print("Ready", elapsed, "ms", label, "WASM requests", paths.count("/index.wasm"))
        require(label == "Online only", "Missing offline fallback should prevent installation")
        payload = TEXT.encode()
        image = output / (engine + ".png")
        generate(page, None, payload, image)
        reference_read(codec, image, payload)
        result = read_input(page, image, payload, output / (engine + ".bin"))
        print("PASS PNG generation, Windows decode and Web readback", result["sha256"])
        require(elapsed < 30000, "Online fallback too slow on loopback")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("site", "output", "codec"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    args.output.mkdir()
    fallback = "index.offline.html"
    worker = (args.site / "index.service.worker.js").read_text(encoding="utf-8")
    require((args.site / fallback).is_file() and fallback in worker, "Expected offline asset")
    # The server loads its files into memory at construction. Preserve the real export.
    with tempfile.TemporaryDirectory(dir=args.output) as temp:
        for path in args.site.iterdir():
            if path.is_file() and path.name != fallback:
                shutil.copyfile(path, Path(temp) / path.name)
        http = server(temp)
    print("Omitted only", fallback, "from the local test server")
    thread = threading.Thread(target=http.serve_forever, daemon=True)
    thread.start()
    try:
        with sync_playwright() as pw:
            for engine in ("chromium", "firefox", "webkit"):
                exercise(pw, engine, http, args.output, args.codec)
    finally:
        http.shutdown()
        http.server_close()
        thread.join()


if __name__ == "__main__":
    main()
