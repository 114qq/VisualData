"""#118 Local Windows measurements against an unchanged #116 Web directory."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import sys
from tempfile import TemporaryDirectory
import threading
import time

import psutil

SOURCE = "33f3fb9a4d0101f2967e216c4135500b46ddba51"
INVENTORY = "0dc8c0c29477972da77dd03303c0be5715647a0f769d18aa760bab090cb5367b"
HERE = Path(__file__).resolve().parent
STAGES = ("blank", "loaded", "roundtrip", "offline", "offline_max")
SETTLE_MS = 750


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(site, source):
    index = site / "INVENTORY.json"
    check(digest(index) == INVENTORY, "Expected #116 Web inventory")
    meta = json.loads(index.read_bytes())
    files = {p.relative_to(site).as_posix(): digest(p) for p in site.rglob("*") if p.is_file() and p != index}
    check(meta["source"] == SOURCE and meta["files"] == files, "Unexpected Web tree")
    for name, expected in (("browser_test.py", "17f0c53e4b1b0902273bc7659eb16bead0ee1122a34f1f3962d33d012a197e69"),
                           ("serve.py", "b12d67320ca8284d0a48ec7ccdc364b3651db1ea354dfaced91670f34c2a0e68")):
        check(digest(source / "web" / name) == expected, "Unexpected #116 driver")
    sys.path.insert(0, str(source / "web"))
    import browser_test
    return browser_test


def kind(name, args):
    if name.lower() == "node.exe":
        return "driver"
    if name.lower() != "chrome.exe":
        return "other"
    flag = next((s for s in args if s.startswith("--type=")), None)
    if flag is None:
        return "browser"
    value = flag.split("=", 1)[1]
    return value if value in {"renderer", "gpu-process", "utility", "crashpad-handler"} else "other-chrome"


def processes():
    rows, skipped = [], []
    start = time.monotonic()
    for process in psutil.Process().children(recursive=True):
        try:
            label = kind(process.name(), process.cmdline())
            mem = process.memory_full_info()
            rows.append(dict(pid=process.pid, role=label, rss=mem.rss, private=mem.private, uss=mem.uss))
        except psutil.Error as exc:
            skipped.append(dict(pid=process.pid, error=type(exc).__name__))
    return dict(processes=sorted(rows, key=lambda p: p["pid"]), skipped=skipped,
                sweep_ms=round((time.monotonic() - start) * 1000))


def measure(page, record, stage):
    page.wait_for_timeout(SETTLE_MS)
    linear = page.evaluate("() => window.__vdLinearBytes?.() || []")
    check((not linear if stage == "blank" else len(linear) == 1 and linear[0] > 0), "Wasm probe coverage")
    sample = dict(stage=stage, document_wasm_bytes=linear, **processes())
    record["samples"].append(sample)
    roles = {row["role"] for row in sample["processes"]}
    check({"driver", "browser", "renderer"} <= roles, "Incomplete process attribution")
    check(not sample["skipped"], "One or more descendants could not be sampled")
    print(stage, len(sample["processes"]), "processes, document linear bytes", linear, flush=True)


def run(browser_test, site, mobile, record):
    with TemporaryDirectory() as tmp, browser_test.server(site) as server, browser_test.sync_playwright() as pw:
        folder = Path(tmp)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with pw.chromium.launch(channel="chrome", headless=True,
                                    args=["--enable-unsafe-swiftshader", "--disable-dev-shm-usage"]) as browser:
                record["chrome"] = browser.version
                context = browser.new_context(accept_downloads=True, locale="zh-CN", is_mobile=mobile,
                                              has_touch=mobile, viewport=record["viewport"])
                context.add_init_script(path=HERE / "memory.js")
                page = context.new_page()
                page.set_default_timeout(65000)
                errors, requests = [], []
                page.on("pageerror", lambda _: errors.append(True))
                page.on("request", lambda req: requests.append(req.method)
                        if req.url.startswith(("http:", "https:")) else None)
                page.goto("about:blank")
                measure(page, record, "blank")
                page.goto(f"http://127.0.0.1:{server.server_port}/")
                page.wait_for_selector("body[data-ready=true]")
                check(page.evaluate("() => !!navigator.serviceWorker.controller"), "Offline worker")
                measure(page, record, "loaded")
                for stage, size in (("roundtrip", 44), ("offline_max", 3313)):
                    if stage == "offline_max":
                        context.set_offline(True)
                        page.reload()
                        page.wait_for_selector("body[data-ready=true]")
                        measure(page, record, "offline")
                    mark = len(requests)
                    source = None
                    data = browser_test.TEXT.encode("utf8")
                    if stage == "offline_max":
                        data = browser_test.FIXTURES["max"]
                        source = folder / "limit.bin"
                        source.write_bytes(data)
                    check(len(data) == size, "Driver fixture changed")
                    image = folder / (stage + ".png")
                    made = browser_test.generate(page, source, data, image)
                    got = browser_test.read_input(page, image, data, folder / (stage + ".restored"))
                    check(len(requests) == mark and not errors, "Processing request or page error")
                    check(got["sha256"] == made["input_sha256"], "Round-trip mismatch")
                    record["checks"][stage] = dict(length=size, sha256=got["sha256"], processing_requests=0)
                    measure(page, record, stage)
                check(not errors, "Page error")
        finally:
            server.shutdown()


def main(site, source, output):
    check(sys.platform == "win32", "Windows private bytes required")
    driver = verify(site, source)
    output.mkdir()
    for attempt in range(1, 4):
        for mobile in (False, True):
            mode = "mobile-emulation" if mobile else "desktop"
            print("Cold session", mode, attempt, flush=True)
            record = dict(source=SOURCE, inventory=INVENTORY, attempt=attempt, mode=mode,
                          viewport=dict(width=390, height=844) if mobile else dict(width=1220, height=930),
                          os=platform.platform(), python=platform.python_version(), psutil=psutil.__version__,
                          settle_ms=SETTLE_MS, samples=[], checks={}, status="failed")
            try:
                run(driver, site, mobile, record)
                record["status"] = "passed"
            finally:
                (output / f"{mode}-{attempt}.json").write_bytes((json.dumps(record, indent=2) + "\n").encode())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("site", "source", "output"):
        cli.add_argument(key, type=Path)
    main(**vars(cli.parse_args()))
