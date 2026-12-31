"""Test a cold start with Chrome's per-origin storage quota in a fresh profile."""

import argparse
from pathlib import Path
import sys
import threading
import time

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "web"))
from browser_test import TEXT, generate, read_input, reference_read, require
from serve import server


def exercise(browser, args, http):
    origin = f"http://127.0.0.1:{http.server_port}"
    with browser.new_context(locale="en", accept_downloads=True) as ctx:
        page = ctx.new_page()
        cdp = ctx.new_cdp_session(page)
        target = {"origin": origin}
        if args.limit:
            cdp.send("Storage.overrideQuotaForOrigin", dict(target, quotaSize=args.limit))
        try:
            usage = cdp.send("Storage.getUsageAndQuota", target)
            print("Chrome", browser.version, "override", usage["overrideActive"],
                  "quota", usage["quota"], "used", usage["usage"])
            require(usage["overrideActive"] == bool(args.limit), "Unexpected quota override")
            if args.limit:
                require(usage["quota"] == args.limit, "Failed to set the origin quota")
            transitions = {}

            def observe(event):
                for item in event["versions"]:
                    if item["scriptURL"] != origin + "/index.service.worker.js":
                        continue
                    state = item["status"]
                    if state not in transitions:
                        transitions[state] = round(1000 * (time.monotonic() - start))
                        print("Worker", state, transitions[state], "ms")

            cdp.send("ServiceWorker.enable")
            cdp.on("ServiceWorker.workerVersionUpdated", observe)
            start = time.monotonic()
            page.goto(origin + "/")
            page.wait_for_selector("body[data-ready=true]", timeout=95000)
            ready = round(1000 * (time.monotonic() - start))
            label = page.locator("#offline").inner_text()
            wasm = sum(d[0] == "/index.wasm" for d in http.deliveries)
            print("Ready", ready, "ms", label, "WASM requests", wasm)
            if args.limit:
                require("redundant" in transitions, "Expected rejected installation")
                require(label == "Online only", "Offline readiness incorrectly claimed")
                print("Wait after rejection", ready - transitions["redundant"], "ms")
            else:
                require(label == "Offline ready" and wasm == 1, "Normal install changed")
            count = len(http.deliveries)
            payload = TEXT.encode()
            image = args.output / "synthetic.png"
            generated = generate(page, None, payload, image)
            reference_read(args.codec, image, payload)
            recovered = read_input(page, image, payload, args.output / "recovered.bin")
            require(len(http.deliveries) == count, "Unexpected request to the local server")
            print("PASS PNG generation, Windows decode and Web readback",
                  generated["input_sha256"], recovered["sha256"])
            if args.limit:
                # A broad loopback guard below the former one-minute fallback.
                require(ready - transitions["redundant"] < 20000,
                        "Web boot stalled after offline cache installation failed")
        finally:
            if args.limit:
                cdp.send("Storage.overrideQuotaForOrigin", target)
                require(not cdp.send("Storage.getUsageAndQuota", target)["overrideActive"],
                        "Failed to reset test origin quota")
                print("Origin quota reset")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("site", "output", "codec"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--limit", type=int, default=0, help="bytes, zero for normal control")
    args = parser.parse_args()
    args.output.mkdir()
    http = server(args.site)
    thread = threading.Thread(target=http.serve_forever, daemon=True)
    thread.start()
    try:
        with sync_playwright() as pw, pw.chromium.launch(
                channel="chrome", args=["--enable-unsafe-swiftshader"]) as browser:
            exercise(browser, args, http)
    finally:
        http.shutdown()
        http.server_close()
        thread.join()


if __name__ == "__main__":
    main()
