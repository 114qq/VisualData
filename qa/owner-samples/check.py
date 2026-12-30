"""Check local sample downloads and byte comparisons in a clean, offline browser."""
import argparse
import base64
from pathlib import Path
from struct import unpack
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

from prepare import FIXTURES, NEGATIVE, check, digest, verify_samples


def inspect(browser, folder, standalone):
    page = browser.new_page(viewport={"width": 1150, "height": 820}, offline=True)
    page.set_default_timeout(15000)
    requests, errors = [], []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("request", lambda request: requests.append(request.url) if not request.url.startswith("file:") else None)
    page.goto(standalone.as_uri())
    result = page.locator("#result")
    actual = page.locator("#actual")
    picker = page.locator("#pick")

    def state(value):
        page.locator(f'#result[data-state="{value}"]').wait_for()
        if value == "ready":
            check(not actual.text_content() and not actual.is_visible(), "Stale recovered digest")

    def choose(file):
        with page.expect_file_chooser() as chooser:
            page.locator("#drop").click()
        chooser.value.set_files(file)

    def download(link, path):
        with page.expect_download() as event:
            link.click()
        item = event.value
        check(item.suggested_filename == path.name, "Download name")
        check(item.path().read_bytes() == path.read_bytes(), "Downloaded bytes")

    try:
        buttons = page.locator("nav button")
        check(buttons.count() == len(FIXTURES), "Sample count")
        for index, (name, _, data) in enumerate(FIXTURES):
            buttons.nth(index).click()
            state("ready")
            path = folder / name
            check(path.read_bytes() == data, "Input bytes")
            check(page.locator("#hash").inner_text() == digest(data), "Displayed digest")
            png = path.with_suffix(".png").read_bytes()
            width, height = unpack(">II", png[16:24])
            size = page.locator("#card").evaluate("""async img => {
                await img.decode();
                return [img.naturalWidth, img.naturalHeight];
            }""")
            check(size == [width, height], "Rendered size differs")
            src = page.locator("#card").get_attribute("src")
            check(base64.b64decode(src.split(",", 1)[1], validate=True) == png, "Rendered PNG differs")
            download(page.locator("#original"), path)
            download(page.locator("#png"), path.with_suffix(".png"))
            choose({"name": "recovered.bin", "mimeType": "application/octet-stream", "buffer": data})
            state("ok")
            check(str(len(data)) in result.inner_text() and actual.is_visible()
                  and actual.inner_text() == digest(data), "Recovered digest or length")
            choose(folder / "oversize-3314.bin")
            state("error")
            check(not actual.text_content(), "Old hash after oversized input")
            if data:
                bad = data[:-1] + bytes([data[-1] ^ 1])
                choose({"name": name, "mimeType": "application/octet-stream", "buffer": bad})
                state("error")
                check(f"第 {len(data)} 个字节" in result.inner_text(), "Wrong mismatch position")
                check(actual.inner_text() == digest(bad), "Mismatch digest")
        for path in ("oversize-3314.bin", "truncated.png", *NEGATIVE):
            if path in NEGATIVE:
                check(digest((folder / path).read_bytes()) == NEGATIVE[path], "Rejection sample " + path)
            download(page.locator(f'footer a[download="{path}"]'), folder / path)
        buttons.first.click()
        page.evaluate("""() => {
            const transfer = new DataTransfer();
            transfer.items.add(new File(["Hello, VDCode!"], "from-another-app.bin"));
            const event = new Event("drop", {bubbles:true, cancelable:true});
            Object.defineProperty(event, "dataTransfer", { value: transfer });
            document.getElementById("drop").dispatchEvent(event);
        }""")
        state("ok")
        picker.dispatch_event("cancel")
        state("ready")
        # Hold a read until the user changes samples. A stale success must not reappear.
        page.evaluate("""async () => {
            let finish;
            const pending = compare([{size:14, arrayBuffer: () => new Promise(r => {finish = r})}]);
            select(1);
            finish(new TextEncoder().encode("Hello, VDCode!").buffer);
            await pending;
        }""")
        state("ready")
        # Changing the expected hash must prevent a pass even if every recovered byte matches.
        page.evaluate("""async () => {
            const entry = cards[0], saved = entry.sha256;
            entry.sha256 = "0".repeat(64);
            select(0);
            try { await compare([new File(["Hello, VDCode!"], "copy.bin")]); }
            finally { entry.sha256 = saved; }
        }""")
        state("error")
        check("摘要不一致" in result.inner_text(), "Expected digest was not checked")
        # Change selection after the read but before the digest resolves.
        page.evaluate("""async () => {
            const api = crypto.subtle;
            let begin, complete;
            const started = new Promise(resolve => { begin = resolve; });
            Object.defineProperty(api, "digest", {configurable:true, value: () => {
                begin();
                return new Promise(resolve => { complete = resolve; });
            }});
            try {
                const pending = compare([new File(["Hello, VDCode!"], "copy.bin")]);
                await Promise.race([started, pending.then(() => { throw Error("Digest never started"); })]);
                select(1);
                complete(new Uint8Array(32).buffer);
                await pending;
            } finally { delete api.digest; }
        }""")
        state("ready")
        page.set_viewport_size({"width": 390, "height": 844})
        check(page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Horizontal overflow")
        check(not requests and not errors, (requests, errors))
        print(browser.browser_type.name, browser.version, "PASS", len(FIXTURES),
              "pairs, standalone HTML, 18 downloads, raw bytes, both SHA-256 values, digest control, length refusals,",
              "drop, cancel, late read and digest, narrow width, no network")
    finally:
        page.close()


def main(folder, engines):
    verify_samples(folder)
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        standalone = Path(tmp) / "offline.html"
        standalone.write_bytes((folder / "index.html").read_bytes())
        for engine in engines:
            options = {"channel": "chrome"} if engine == "chromium" else {}
            with getattr(pw, engine).launch(**options) as browser:
                inspect(browser, folder, standalone)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("engines", nargs="+", choices=("chromium", "firefox", "webkit"))
    args = parser.parse_args()
    main(args.folder.resolve(), args.engines)
