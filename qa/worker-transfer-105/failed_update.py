"""An incomplete active cache plus a rejected update on a disposable loopback origin."""
import argparse
from pathlib import Path
import shutil
import sys
import tempfile

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "web-polish-105"))
from upgrade import ready, require, serve


def test(browser, original, broken):
    with browser.new_context(locale="en") as ctx:
        page = ctx.new_page()
        with serve(original) as port:
            url = f"http://127.0.0.1:{port}/"
            page.goto(url)
            key = ready(page, "VDCode")
            page.fill("#text", "synthetic pending text")
            removed = page.evaluate("""async key => {
                const reg = await navigator.serviceWorker.ready;
                window.prior = reg.active;
                if (!prior || prior !== navigator.serviceWorker.controller) return false;
                return (await caches.open(key)).delete("index.pck");
            }""", key)
            require(removed, "Expected an active client and a cached PCK")
        with serve(broken, port):
            page.evaluate("""async () => {
                const reg = await navigator.serviceWorker.ready;
                window.changes = [];
                reg.addEventListener('updatefound', () => {
                    const candidate = reg.installing;
                    const record = () => changes.push(candidate.state);
                    candidate.addEventListener('statechange', record);
                    record();
                }, {once:true});
                await reg.update();
            }""")
            page.wait_for_function("window.changes.includes('redundant')", timeout=20000)
            print("Rejected update", page.evaluate("window.changes"))
            require(page.evaluate("""async () => {
                const reg = await navigator.serviceWorker.ready;
                return reg.active === prior && prior === navigator.serviceWorker.controller &&
                    prior.state === 'activated' && !reg.waiting;
            }"""), "Unexpected controller change")
            # Trigger a lifecycle recheck without changing host network settings.
            page.evaluate("window.dispatchEvent(new Event('online'))")
            page.wait_for_function("document.getElementById('offline').textContent === 'Online only'")
            require(page.input_value("#text") == "synthetic pending text", "Data lost on failed update")
            print("PASS prior controller remains active, incomplete cache reported, text retained")
            page.reload()
            page.wait_for_selector("body[data-ready=true]", timeout=30000)
            require(page.evaluate("!!navigator.serviceWorker.controller"), "Lost prior worker")
            require(page.locator("#offline").inner_text() == "Online only", "Stale cache marker")
            require(page.locator("#submit").is_enabled(), "Engine unavailable")
            print("PASS reload online with an active registration and missing PCK cache entry")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("site", type=Path)
    site = parser.parse_args().site
    with tempfile.TemporaryDirectory() as td:
        broken = Path(td) / "fixture"
        shutil.copytree(site, broken, ignore=shutil.ignore_patterns("index.offline.html"))
        target = broken / "index.service.worker.js"
        worker = target.read_text(encoding="utf-8")
        require('const version = prefix + "' in worker and "index.offline.html" in worker,
                "Unexpected worker")
        # Isolate the attempted update in a distinct version. Its required shell returns 404.
        target.write_text(worker.replace('const version = prefix + "', 'const version = prefix + "test-'),
                          encoding="utf-8", newline="\n")
        with sync_playwright() as pw, pw.chromium.launch(
                channel="chrome", args=["--enable-unsafe-swiftshader"]) as browser:
            print("Chrome", browser.version)
            test(browser, site, broken)


if __name__ == "__main__":
    main()
