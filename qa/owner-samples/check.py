"""Check local sample downloads and byte comparisons in a clean, offline browser."""
import argparse
import base64
from pathlib import Path
from struct import unpack

from playwright.sync_api import sync_playwright

from prepare import FIXTURES, check, digest


def inspect(browser, folder):
    page = browser.new_page(viewport={"width": 1150, "height": 820}, offline=True)
    page.set_default_timeout(15000)
    requests, errors = [], []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("request", lambda request: requests.append(request.url) if not request.url.startswith("file:") else None)
    page.goto((folder / "index.html").as_uri())
    result = page.locator("#result")
    picker = page.locator("#pick")

    def state(value):
        page.locator(f'#result[data-state="{value}"]').wait_for()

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
            check(str(len(data)) in result.inner_text(), "Length report")
            choose(folder / "oversize-3314.bin")
            state("error")
            if data:
                bad = data[:-1] + bytes([data[-1] ^ 1])
                choose({"name": name, "mimeType": "application/octet-stream", "buffer": bad})
                state("error")
                check(f"第 {len(data)} 个字节" in result.inner_text(), "Wrong mismatch position")
        for path in ("oversize-3314.bin", "truncated.png"):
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
        page.set_viewport_size({"width": 390, "height": 844})
        check(page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Horizontal overflow")
        check(not requests and not errors, (requests, errors))
        print(browser.browser_type.name, browser.version, "PASS", len(FIXTURES),
              "pairs, 16 downloads, content and length refusals, drop, cancel, late result, narrow width, no network")
    finally:
        page.close()


def main(folder, engines):
    for line in (folder / "SHA256SUMS").read_text(encoding="utf8").splitlines():
        expected, name = line.split("  ")
        check((folder / name).parent == folder and digest((folder / name).read_bytes()) == expected, name)
    with sync_playwright() as pw:
        for engine in engines:
            options = {"channel": "chrome"} if engine == "chromium" else {}
            with getattr(pw, engine).launch(**options) as browser:
                inspect(browser, folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("engines", nargs="+", choices=("chromium", "firefox", "webkit"))
    args = parser.parse_args()
    main(args.folder.resolve(), args.engines)
