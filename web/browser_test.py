"""Drive the shipping page. All fixture selection goes through visible buttons."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import threading
import time
from urllib.parse import urlsplit

import cv2
import numpy as np
from playwright.sync_api import sync_playwright
import psutil

from serve import server

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "research/A0"))
import experiment
import verify
from decoder import decode_image
from make_vdcode import make_card

TEXT = "Sample · 中文 · 日本語 · 🌱\nLine 2"
FIXTURES = {
    "empty": b"",
    "binary": bytes.fromhex("00 ff 80 0d 0a 41 00"),
    "bom-mixed": b"\xef\xbb\xbf" + "中文\r\nline two\n日本語\r\n".encode(),
    "max": bytes((n * 37 + 11) % 256 for n in range(3313)),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(value, label):
    if not value:
        raise AssertionError(label)


def reference_encode(codec, root, label, payload):
    image = root / f"reference-{label}.png"
    source = root / f"{label}.bin"
    source.write_bytes(payload)
    if codec:
        subprocess.run([codec, "encode", "--input", source, "--output", image],
                       capture_output=True, check=True, timeout=90)
    else:
        make_card(payload, image)
    return source, image


def reference_read(codec, image, payload):
    if codec:
        output = image.with_suffix(".recovered")
        subprocess.run([codec, "decode", "--image", image, "--output", output],
                       capture_output=True, check=True, timeout=90)
        actual = output.read_bytes()
    else:
        actual = decode_image(image)
    require(actual == payload, f"{image.name} recovered bytes differ")


def invalid_inputs(root):
    # All three copies have a valid CRC for an unsupported profile. This is a
    # real M001 raster with a deliberately invalid header, not random noise.
    rows = verify.encode(64, 3, b"sample")["matrix"]
    original = np.asarray([list(map(int, row)) for row in rows], dtype=np.int8)
    modified = original.copy()
    for (y, x), bit in zip(verify.layout(64)[1], verify.bits(verify.header(64, 2, 6)) * 3):
        modified[y + 4, x + 4] = bit
    require(cv2.imwrite(str(root / "profile.png"), experiment.render(modified, 3)), "profile")
    original[4:11, 4:11] = 1
    require(cv2.imwrite(str(root / "damage.png"), experiment.render(original, 3)), "damage")
    (root / "invalid.png").write_bytes(b"not an image")
    (root / "empty.png").write_bytes(b"")
    (root / "dimensions.png").write_bytes(
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" + (16000).to_bytes(4, "big") * 2)
    with (root / "oversize.png").open("wb") as output:
        output.truncate(16_000_001)
    return ["profile", "damage", "invalid", "empty", "dimensions", "oversize"]


def rss():
    # Sample the Playwright driver + descendants. This includes browser helpers
    # and can double-count shared memory. It is not the JS heap or peak RSS.
    total = 0
    for p in psutil.Process().children(recursive=True):
        try:
            total += p.memory_info().rss
        except psutil.Error:
            pass
    return total


def choose(page, selector, path):
    with page.expect_file_chooser(timeout=12000) as picker:
        page.locator(selector).click()
    picker.value.set_files(path)


def download(page, selector, path):
    with page.expect_download(timeout=18000) as captured:
        page.locator(selector).click()
    captured.value.save_as(path)
    return path.read_bytes()


def success(page, selector, payload):
    page.wait_for_selector(selector + ":enabled")
    require(page.locator("#digest").text_content() == sha(payload), "Displayed SHA-256")


def read_input(page, image, data, target):
    page.locator("#read").click()
    choose(page, "#pick", image)
    success(page, "#bytes", data)
    recovered = download(page, "#bytes", target)
    require(recovered == data, "Browser download differs")
    return {"input": image.name, "output_bytes": len(recovered), "sha256": sha(recovered)}


def generate(page, path, data, image):
    page.locator("#create").click()
    if path:
        choose(page, "#pick", path)
        page.wait_for_function("name => document.getElementById('filename').textContent === name", arg=path.name)
    else:
        page.locator("#text").fill(TEXT)
    start = time.monotonic()
    page.locator("#submit").click()
    success(page, "#png", data)
    duration = round(1000 * (time.monotonic() - start))
    png = download(page, "#png", image)
    require(png.startswith(b"\x89PNG\r\n\x1a\n"), "PNG signature")
    return {"input_bytes": len(data), "input_sha256": sha(data), "png_sha256": sha(png),
            "generate_and_verify_ms": duration}


def cancel_picker(page, mode):
    # The actual file input and Godot callback run. Playwright does not drive
    # the OS dialog's Cancel button, so deliver the browser cancel event here.
    with page.expect_file_chooser() as chooser:
        page.locator("#pick").click()
    element = chooser.value.element
    element.dispatch_event("cancel")
    require(not element.evaluate("el => el.isConnected"), "Cancelled picker still attached")
    require(page.locator("#notice").inner_text() == "已取消选择。", "Missing cancel feedback")
    require(page.locator("#png").is_disabled() and page.locator("#bytes").is_disabled()
            and page.locator("#verified").is_hidden() and not page.locator("#digest").text_content()
            and not page.locator("#contents").text_content(), "Cancelled picker left a stale result")
    if mode == "create":
        require(page.locator("#text").input_value() == TEXT and page.locator("#submit").is_enabled(),
                "Cancelled import lost typed text or blocked retry")
    else:
        require(page.locator("#open").is_enabled() and page.locator("#open").is_visible(),
                "Cancelled read blocked retry")
    print("PICKER cancel event after verified", mode, flush=True)


def hold_selection(page, source):
    # Hold just this File's real bytes, without changing the app's callbacks
    # or timing a click against a sleep. Each chooser has its own release.
    with page.expect_file_chooser() as chooser:
        page.locator("#pick").click()
    element = chooser.value.element
    page.evaluate("""input => {
        input.addEventListener("change", () => {
            const file = input.files[0];
            const read = file.arrayBuffer.bind(file);
            file.arrayBuffer = async () => {
                const data = await read();
                await new Promise(resolve => { input.releaseRead = resolve; });
                return data;
            };
        }, {once: true, capture: true});
    }""", element)
    chooser.value.set_files(source)
    page.wait_for_function("el => !!el.releaseRead", arg=element, timeout=8000)
    require(page.locator("#pick").is_disabled(), "File read did not start")
    return element


def release_selection(page, element):
    page.evaluate("el => el.releaseRead()", element)
    page.wait_for_function("el => !el.isConnected", arg=element, timeout=8000)


def stale_selections(page, folder, codec):
    # From Read, switch tabs during a valid PNG read. Its delayed callback
    # must leave a newer import alone, even with mismatched payload types.
    pending = hold_selection(page, folder / "typed.png")
    page.locator("#create").click()
    binary = folder / "picker.bin"
    binary.write_bytes(FIXTURES["binary"])
    choose(page, "#pick", binary)
    page.wait_for_function("document.getElementById('filename').textContent === 'picker.bin'")
    notice = page.locator("#notice").inner_text()
    require(not page.locator("#notice.error").count(), "Replacement import failed")
    release_selection(page, pending)
    # A stale PNG may exceed the new import limit and trigger an error even
    # when the displayed filename still looks right. Check the real retry.
    require(page.locator("#create").get_attribute("aria-pressed") == "true"
            and page.locator("#filename").inner_text() == binary.name
            and page.locator("#notice").inner_text() == notice
            and not page.locator("#notice.error").count() and page.locator("#submit").is_enabled()
            and not page.locator("#digest").text_content() and page.locator("#bytes").is_disabled(),
            "Late Read changed the new Create state")
    page.locator("#submit").click()
    success(page, "#png", FIXTURES["binary"])
    print("PICKER late Read ignored, new import verified", flush=True)

    # Same purpose, different selection. Release the earlier read only after
    # the replacement has been verified. Check the actual downloaded PNG too.
    older = folder / "earlier.txt"
    older.write_bytes(TEXT.encode())
    earlier = hold_selection(page, older)
    page.locator("#new").click()
    output = folder / "picker.png"
    generated = generate(page, binary, FIXTURES["binary"], output)
    release_selection(page, earlier)
    success(page, "#png", FIXTURES["binary"])
    require(page.locator("#filename").inner_text() == binary.name, "Late file replaced newer import")
    repeated = download(page, "#png", folder / "picker-after.png")
    require(sha(repeated) == generated["png_sha256"], "Late file changed verified download")
    reference_read(codec, output, FIXTURES["binary"])
    require(not page.locator('input[type="file"]').count(), "Picker leaked DOM inputs")
    print("PICKER late import ignored, exact PNG retained", generated["png_sha256"], flush=True)
    return generated


def negative_controls(page, folder):
    for case in invalid_inputs(folder):
        choose(page, "#pick", folder / (case + ".png"))
        page.wait_for_selector("#notice.error")
        require(page.locator("#bytes").is_disabled() and not page.locator("#digest").text_content()
                and page.locator("#contents").is_hidden(), f"Stale recovery for {case}")
        print("REJECT", case, flush=True)
    page.locator("#create").click()
    huge = folder / "3314.bin"
    huge.write_bytes(b"x" * 3314)
    choose(page, "#pick", huge)
    page.wait_for_selector("#notice.error")
    require(page.locator("#submit").is_disabled() and page.locator("#png").is_disabled(), "oversize file")
    page.locator("#new").click()
    page.locator("#text").fill("é" * 1657)
    require(page.locator("#submit").is_disabled() and page.locator("#png").is_disabled(), "oversize text")
    print("REJECT 3314-byte file and Unicode editor input", flush=True)


def check_eviction(browser, url):
    """Never clear the normal round-trip context or an existing user profile."""
    probe = browser.new_context(locale="zh-CN")
    try:
        page = probe.new_page()
        page.set_default_timeout(65000)
        page.goto(url)
        page.wait_for_selector("body[data-ready=true]")
        require(page.locator("#offline.ready").count() == 1, "Fresh cache not recognized")
        cache = page.evaluate("""async () => {
            const names = (await caches.keys()).filter(k => k.startsWith("visualdata:" + location.href + ":"));
            if (names.length !== 1) return null;
            const current = await caches.open(names[0]);
            if (!(await current.delete("index.pck"))) return null;
            return names[0];
        }""")
        require(cache, "Cannot isolate a partial cache")
        for case in ("missing-pck", "missing-all"):
            if case == "missing-all":
                require(page.evaluate("name => caches.delete(name)", cache), "Cache not removed")
            page.reload()
            page.wait_for_selector("body[data-ready=true]")
            require(page.evaluate("() => !!navigator.serviceWorker.controller"), "Worker lost control")
            require(page.locator("#offline.ready").count() == 0, "False offline claim " + case)
            require(page.locator("#offline").inner_text() == "离线缓存不可用", "Wrong availability text")
            page.locator("#text").fill("online")
            require(page.locator("#submit").is_enabled(), "Online work blocked after cache loss")
            print("PASS cache loss", case, flush=True)
    finally:
        probe.close()


def exercise(playwright, args, mobile):
    tag = args.engine + ("-mobile" if mobile else "")
    folder = args.results / tag
    folder.mkdir(parents=True)
    http = server(args.site)
    url = f"http://127.0.0.1:{http.server_port}/"
    threading.Thread(target=http.serve_forever, daemon=True).start()
    options = {"headless": not args.headed}
    if args.engine == "chromium":
        options["args"] = ["--enable-unsafe-swiftshader", "--disable-dev-shm-usage"]
        if args.chrome:
            options["channel"] = "chrome"
    if args.engine == "firefox":
        options["firefox_user_prefs"] = {"webgl.force-enabled": True, "webgl.enable-webgl2": True,
                                          "webgl.disable-fail-if-major-performance-caveat": True}
    browser = getattr(playwright, args.engine).launch(**options)
    viewport = {"width": 390, "height": 844} if mobile else {"width": 1220, "height": 930}
    context = browser.new_context(viewport=viewport, accept_downloads=True, has_touch=mobile,
                                  is_mobile=mobile and args.engine != "firefox", locale="zh-CN")
    page = context.new_page()
    page.set_default_timeout(65000)
    errors = []
    requests = []
    allowed = {"/" + asset.name for asset in args.site.iterdir()} | {"/", "/favicon.ico"}

    def observe(request):
        if request.url.startswith(("blob:", "data:")):
            return
        route = urlsplit(request.url)
        if (not request.url.startswith(url) or request.method != "GET" or request.post_data
                or route.query or route.path not in allowed):
            errors.append("Unexpected network request")
        else:
            requests.append(route.path)

    context.on("request", observe)
    page.on("pageerror", lambda exc: errors.append(str(exc)[:240]))
    page.on("console", lambda msg: print(tag, msg.type, msg.text[:220], flush=True)
            if msg.type in ("error", "warning") else None)
    record = {"wasm_sha256": sha((args.site / "index.wasm").read_bytes()),
              "pck_sha256": sha((args.site / "index.pck").read_bytes()),
              "engine": args.engine, "version": browser.version, "platform": platform.platform(),
              "mobile_emulation": mobile, "viewport": viewport, "runs": [],
              "reference": "Windows executable" if args.codec else "Python source",
              "codec_sha256": sha(args.codec.read_bytes()) if args.codec else None,
              "browser_process_rss_bytes": {}, "status": "failed"}
    try:
        start = time.monotonic()
        page.goto(url)
        page.wait_for_selector("body[data-ready=true]")
        record["cold_ms"] = round((time.monotonic() - start) * 1000)
        record["browser_process_rss_bytes"]["ready"] = rss()
        require(page.evaluate("() => !!navigator.serviceWorker.controller"), "No active service worker")
        require(not page.evaluate("() => window.crossOriginIsolated"), "Unneeded cross-origin isolation")
        require(page.locator("#offline.ready").count() == 1, "Offline marker missing")
        for locale, name, label, detail in (
            ("en", "Language", "Offline cache present", "contents are not verified"),
            ("ja", "表示言語", "オフライン用キャッシュあり", "完全性は検証しません"),
            ("zh_CN", "界面语言", "离线缓存条目齐全", "不验证文件内容的完整性"),
        ):
            page.locator("#language").select_option(locale)
            require(page.locator("#language").get_attribute("aria-label") == name, "Language label")
            status = page.locator("#offline")
            require(status.inner_text() == label, "Cache label " + locale)
            require(status.get_attribute("aria-describedby") == "cache-info", "Cache description link")
            hint = page.locator("#cache-info").text_content()
            require(detail in hint and status.get_attribute("title") == hint, "Cache explanation " + locale)
            require(page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Overflow " + locale)
            require("3,313" in page.locator("#warning").inner_text(), "Missing capacity warning")
            require(page.evaluate("""() => {
                const warning = document.querySelector("#warning").getBoundingClientRect();
                return warning.height > 0 && warning.bottom <= innerHeight &&
                    warning.bottom <= document.querySelector("#pick").getBoundingClientRect().top;
            }"""), "Warning should precede import in the first viewport")
        record["network"] = {"http_body_bytes": sum(x[1] for x in http.deliveries),
                             "decoded_bytes": sum(x[2] for x in http.deliveries),
                             "wasm_requests": sum(x[0] == "/index.wasm" for x in http.deliveries)}
        require(record["network"]["wasm_requests"] == 1, "Expected a single cold WASM transfer")
        print("READY", tag, browser.version, record["cold_ms"], record["network"], flush=True)
        page.screenshot(path=folder / "initial.png", full_page=True)
        mark = len(requests)
        served = len(http.deliveries)
        data = TEXT.encode()
        generated = generate(page, None, data, folder / "typed.png")
        reference_read(args.codec, folder / "typed.png", data)
        record["runs"].append({"case": "text", **generated})
        record["browser_process_rss_bytes"]["verified"] = rss()
        page.locator("#language").select_option("ja")
        success(page, "#png", data)
        page.locator("#language").select_option("zh_CN")
        page.screenshot(path=folder / "create.png", full_page=True)
        cancel_picker(page, "create")
        page.locator("#submit").click()
        success(page, "#png", data)
        page.locator("#text").fill("changed")
        require(page.locator("#png").is_disabled(), "Stale text preview")
        read_input(page, folder / "typed.png", data, folder / "typed.bin")
        require(page.locator("#contents").text_content() == TEXT, "UTF-8 preview")
        cancel_picker(page, "read")
        record["picker"] = stale_selections(page, folder, args.codec)
        require(len(requests) == mark and len(http.deliveries) == served,
                "Unexpected request during local processing")
        record["requests_during_roundtrip"] = len(requests) - mark
        if not mobile:
            check_eviction(browser, url)
        # Stop the origin, then reload. The app must start and transfer files
        # without the loopback server, including in engines without offline emulation.
        http.shutdown()
        http.server_close()
        start = time.monotonic()
        page.reload()
        page.wait_for_selector("body[data-ready=true]")
        require(page.locator("#offline.ready").count() == 1, "Complete offline cache not recognized")
        record["offline_reload_ms"] = round((time.monotonic() - start) * 1000)
        print("OFFLINE", tag, record["offline_reload_ms"], flush=True)
        for case, data in FIXTURES.items():
            if mobile and case != "binary":
                continue
            source, original = reference_encode(args.codec, folder, case, data)
            output = folder / ("web-" + case + ".png")
            generated = generate(page, source, data, output)
            reference_read(args.codec, output, data)
            recovered = read_input(page, original, data, folder / ("saved-" + case + ".bin"))
            record["runs"].append({"case": case, **generated, **recovered})
            print("EXACT", tag, case, len(data), sha(data), flush=True)
        page.locator("#grid").click()
        require(page.locator("#grid").get_attribute("aria-pressed") == "true", "Grid toggle failed")
        page.locator("#in").click()
        page.locator("#fit").click()
        require(page.evaluate("() => document.documentElement.scrollWidth <= innerWidth"), "Horizontal overflow")
        page.screenshot(path=folder / "read.png", full_page=True)
        if not mobile:
            negative_controls(page, folder)
        stored = page.evaluate("""async () => {
            const names = await caches.keys();
            const urls = [];
            for (const name of names) {
                const entries = await (await caches.open(name)).keys();
                urls.push(...entries.map(item => item.url));
            }
            return urls;
        }""")
        require(stored and all(item.startswith(url) and urlsplit(item).path in allowed
                               and not urlsplit(item).query for item in stored),
                "Unexpected offline cache entry")
        record["cached_assets"] = sorted(urlsplit(item).path for item in stored)
        require(not errors, str(errors))
        record["browser_process_rss_bytes"]["after_offline"] = rss()
        record["status"] = "passed"
        print("PASS", tag, flush=True)
    finally:
        if record["status"] != "passed":
            print("FAILED", tag, "errors", errors, "requests", requests, flush=True)
            page.screenshot(path=folder / "failure.png", full_page=True, timeout=5000)
        record["requests"] = requests
        record["errors"] = errors
        (folder / "result.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf8")
        browser.close()
        http.shutdown()
        http.server_close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("site", type=Path)
    parser.add_argument("results", type=Path)
    parser.add_argument("engine", choices=["chromium", "firefox", "webkit"])
    parser.add_argument("--codec", type=Path, help="Use the verified Windows P0 executable")
    parser.add_argument("--headed", action="store_true")
    parser.add_argument("--chrome", action="store_true", help="Use an installed Chrome for Chromium tests")
    args = parser.parse_args()
    with sync_playwright() as playwright:
        exercise(playwright, args, False)
        exercise(playwright, args, True)
