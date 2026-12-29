"""Check both manifest ZIPs and capture the documented sample outside the site."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
import threading
from zipfile import ZipFile

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent


def check(condition, description):
    if not condition:
        raise ValueError(description)


def digest(data):
    return sha256(data).hexdigest()


def verify(path, entry):
    data = path.read_bytes()
    check(len(data) == entry["bytes"] and digest(data) == entry["sha256"], "ZIP mismatch")
    with ZipFile(BytesIO(data)) as archive:
        check(archive.read("SOURCE_COMMIT.txt").decode().strip() == entry["source"], "source")
    print(entry["name"], len(data), digest(data))


def capture(browser, url, lang, folder, sample):
    page = browser.new_page(viewport={"width": 1240, "height": 820},
                            locale=lang, accept_downloads=True)
    page.goto(url)
    page.wait_for_selector("body[data-ready=true]")
    check(page.locator("#language").input_value().startswith(lang[:2]), "locale")
    with page.expect_file_chooser() as choice:
        page.locator("#pick").click()
    choice.value.set_files(sample)
    page.locator("#submit").click()
    page.wait_for_selector("#png:enabled")
    checksum = digest(sample.read_bytes())
    check(page.locator("#digest").text_content() == checksum, "create digest")
    page.wait_for_timeout(450)
    page.screenshot(path=folder / f"{lang}-create.png", full_page=True)
    with page.expect_download() as download:
        page.locator("#png").click()
    png = folder / f"{lang}-sample.png"
    download.value.save_as(png)
    page.locator("#read").click()
    with page.expect_file_chooser() as choice:
        page.locator("#open").click()
    choice.value.set_files(png)
    page.wait_for_selector("#bytes:enabled")
    check(page.locator("#digest").text_content() == checksum, "read digest")
    page.wait_for_timeout(450)
    page.screenshot(path=folder / f"{lang}-read.png", full_page=True)
    with page.expect_download() as download:
        page.locator("#bytes").click()
    check(download.value.suggested_filename == "recovered.bin", "download name")
    recovered = folder / f"{lang}-recovered.bin"
    download.value.save_as(recovered)
    check(recovered.read_bytes() == sample.read_bytes(), "web round trip")
    print(lang, "browser recovered", len(sample.read_bytes()), checksum, "PNG", digest(png.read_bytes()))
    page.close()
    return png


def main(args):
    builds = json.loads(args.manifest.read_text(encoding="utf8"))
    verify(args.windows, builds["windows"])
    verify(args.web, builds["web"])
    args.output.mkdir(parents=True, exist_ok=False)
    with ZipFile(args.windows) as outer:
        checksum, filename = outer.read("SHA256SUMS").decode().strip().split()
        inner = outer.read(filename)
        check(digest(inner) == checksum, "inner ZIP")
        with ZipFile(BytesIO(inner)) as windows:
            for name in ["VDCodePrompt.exe", "VDCodePrompt.pck", "VisualData-QUICKSTART.txt"]:
                windows.getinfo(name)
            check(windows.read("codec/vdcode-codec.exe") == args.codec.read_bytes(), "Windows codec")
        print("inner", filename, checksum, "codec", digest(args.codec.read_bytes()))
    export = args.output / "export"
    with ZipFile(args.web) as web:
        web.extractall(export)
    sys.path.insert(0, str(args.source / "web"))
    from serve import server

    sample = ROOT / "assets/hello.txt"
    check(sample.read_bytes() == b"Hello, VDCode!", "fixture")
    with server(export) as http, sync_playwright() as pw:
        threading.Thread(target=http.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(channel="chrome", args=["--enable-unsafe-swiftshader"])
        print("Chrome", browser.version)
        cards = [capture(browser, f"http://127.0.0.1:{http.server_port}/", lang, args.output, sample)
                 for lang in ["zh-CN", "en"]]
        check(cards[0].read_bytes() == cards[1].read_bytes(), "different PNGs")
        check(cards[0].read_bytes() == (ROOT / "assets/hello.png").read_bytes(), "guide PNG")
        browser.close()
        http.shutdown()
    recovered = args.output / "from-windows.txt"
    subprocess.run([args.codec, "decode", "--image", cards[0], "--output", recovered],
                   check=True, timeout=90, capture_output=True)
    check(recovered.read_bytes() == sample.read_bytes(), "Windows round trip")
    print("Windows codec recovered", len(recovered.read_bytes()), digest(recovered.read_bytes()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "windows", "codec", "web", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--manifest", type=Path, default=ROOT / "builds.json")
    main(parser.parse_args())
