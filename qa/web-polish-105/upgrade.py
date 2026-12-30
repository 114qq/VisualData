"""Exercise #116 to #124 on a disposable loopback origin, using synthetic text."""

import argparse
from contextlib import contextmanager
from pathlib import Path
import sys
import threading

from playwright.sync_api import Error, TimeoutError as PlaywrightTimeout, sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "web"))
from serve import server


@contextmanager
def serve(directory, port=0):
    http = server(directory, port)
    thread = threading.Thread(target=http.serve_forever, daemon=True)
    thread.start()
    try:
        yield http.server_port
    finally:
        http.shutdown()
        http.server_close()
        thread.join()


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def ready(page, title):
    page.wait_for_selector("body[data-ready=true]", timeout=45000)
    page.wait_for_selector("#offline.ready", timeout=10000)
    print("Page", page.title(), page.locator("#offline").inner_text())
    require(page.title() == title, "Unexpected build")
    keys = page.evaluate("() => caches.keys()")
    require(len(keys) == 1, "Expected exactly one cache")
    print("Cache revision", keys[0].rsplit(":", 1)[-1])
    return keys[0]


def upgrade(browser, args):
    with browser.new_context(locale="en") as ctx:
        with serve(args.old) as port:
            url = f"http://127.0.0.1:{port}/"
            page = ctx.new_page()
            page.goto(url)
            previous = ready(page, "VisualData")
            page.fill("#text", "synthetic pending data")

        with serve(args.new, port):
            page.evaluate("async () => { const r = await navigator.serviceWorker.ready; await r.update(); }")
            page.wait_for_function("async () => !!(await navigator.serviceWorker.ready).waiting",
                                   timeout=30000)
            require(page.input_value("#text") == "synthetic pending data" and
                    page.title() == "VisualData", "Old tab changed while update waited")
            print("PASS old tab keeps synthetic text while new worker waits")
            page.close()
            current = ctx.new_page()
            current.goto(url)
            active = ready(current, "VDCode")
            require(active != previous, "Old cache still active")
            print("PASS new cache active and old scoped cache removed")

        # Stop the server even in engines whose offline emulation skips loopback.
        if args.engine == "chromium":
            ctx.set_offline(True)
        current.reload()
        require(ready(current, "VDCode") == active, "Cache changed with server down")
        print("PASS offline after upgrade with loopback server stopped")
    return url, port


def cold_start(browser, args, url, port):
    # A separate context has neither registration nor a cached app.
    with browser.new_context(locale="en") as ctx:
        page = ctx.new_page()
        if args.engine == "chromium":
            ctx.set_offline(True)
        try:
            page.goto(url, timeout=10000)
        except PlaywrightTimeout:
            raise
        except Error as exc:
            print("Expected cold offline failure", str(exc).splitlines()[0])
        else:
            raise AssertionError("Fresh context loaded without a server")
        if args.engine == "chromium":
            ctx.set_offline(False)
        with serve(args.new, port):
            page.goto(url)
            active = ready(page, "VDCode")
            require(page.evaluate("(key) => caches.delete(key)", active), "Cache was not removed")
            page.reload()
            page.wait_for_selector("body[data-ready=true]", timeout=45000)
            page.wait_for_function("() => document.querySelector('#offline').innerText === 'Online only'")
            require(page.locator("#offline.ready").count() == 0, "False offline label")
            page.screenshot(path=args.output / "after-eviction.png")
            print("PASS online recovery and no false offline marker after cache removal")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("old", "new", "output"):
        parser.add_argument(field, type=Path)
    parser.add_argument("--engine", choices=("chromium", "firefox", "webkit"), default="chromium")
    args = parser.parse_args()
    options = {}
    if args.engine == "chromium":
        options = {"channel": "chrome", "args": ["--enable-unsafe-swiftshader"]}
    elif args.engine == "firefox":
        options = {"firefox_user_prefs": {
            "webgl.force-enabled": True,
            "webgl.enable-webgl2": True,
            "webgl.disable-fail-if-major-performance-caveat": True,
        }}
    with sync_playwright() as pw, getattr(pw, args.engine).launch(**options) as browser:
        print(args.engine, browser.version)
        url, port = upgrade(browser, args)
        cold_start(browser, args, url, port)


if __name__ == "__main__":
    main()
