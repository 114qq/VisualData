"""Exercise the actual #114 or #116 package against the offline sample kit, from its matching source root."""
import argparse
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import threading

from prepare import FIXTURES, NEGATIVE, check, codec, digest, verify_samples


def verify_owner(folder, owner):
    exe, source = codec(owner)
    check(source in ("e5cb6f949c5e613d8a5f726d449870b12d1900fe", "33f3fb9a4d0101f2967e216c4135500b46ddba51"),
          "Expected #114 or #116")
    for line in (owner / "SHA256SUMS").read_text(encoding="utf8").splitlines():
        if line[66:].startswith("Web/"):
            check(digest((owner / line[66:]).read_bytes()) == line[:64], "Web file differs")
    verify_samples(folder)
    web = Path.cwd() / "web"
    check(digest((web / "browser_test.py").read_bytes()) ==
          "17f0c53e4b1b0902273bc7659eb16bead0ee1122a34f1f3962d33d012a197e69", "Unexpected browser driver")
    sys.path.insert(0, str(web))
    from browser_test import choose, generate, read_input, reference_read, server, sync_playwright

    with TemporaryDirectory() as tmp, server(owner / "Web") as http, sync_playwright() as pw:
        threading.Thread(target=http.serve_forever, daemon=True).start()
        try:
            with pw.chromium.launch(channel="chrome", args=["--enable-unsafe-swiftshader"]) as browser:
                context = browser.new_context(accept_downloads=True, locale="zh-CN")
                page = context.new_page()
                errors, requests = [], []
                page.on("pageerror", lambda exc: errors.append(str(exc)))
                url = f"http://127.0.0.1:{http.server_port}/"
                check(context.request.get(url + "INVENTORY.json").body() ==
                      (owner / "Web/INVENTORY.json").read_bytes(), "Unexpected local preview")
                page.goto(url)
                page.wait_for_selector("body[data-ready=true]")
                check(page.evaluate("() => !!navigator.serviceWorker.controller"), "No offline worker")
                context.set_offline(True)
                page.reload()
                page.wait_for_selector("body[data-ready=true]")
                page.on("request", lambda req: requests.append(req.method)
                        if req.url.startswith(("http:", "https:")) else None)
                print("OFFLINE", browser.version, source, flush=True)
                root = Path(tmp)
                for name, _, raw in FIXTURES:
                    path = folder / name
                    result = read_input(page, path.with_suffix(".png"), raw, root / name)
                    image = root / (name + ".png")
                    generate(page, path, raw, image)
                    reference_read(exe, image, raw)
                    print("EXACT Windows/Web", name, len(raw), result["sha256"], flush=True)
                # Reject from an already verified state in each mode.
                choose(page, "#pick", folder / "oversize-3314.bin")
                page.wait_for_selector("#notice.error")
                check(page.locator("#submit").is_disabled() and page.locator("#png").is_disabled(),
                      "Stale preview after oversized input")
                print("REJECT oversize-3314.bin", flush=True)
                for name in ("truncated.png", *NEGATIVE):
                    read_input(page, folder / "hello.png", FIXTURES[0][2], root / (name + ".hello"))
                    choose(page, "#pick", folder / name)
                    page.wait_for_selector("#notice.error")
                    check(page.locator("#bytes").is_disabled() and not page.locator("#digest").text_content()
                          and page.locator("#contents").is_hidden(), "Stale recovery for " + name)
                    print("REJECT", name, "cleared old result", flush=True)
                check(not errors and not requests, "Page or network error")
                print("PASS 7 pairs, 4 rejections, 0 HTTP requests during exercises, 0 page errors")
        finally:
            http.shutdown()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("samples", type=Path)
    parser.add_argument("owner", type=Path)
    args = parser.parse_args()
    verify_owner(args.samples.resolve(), args.owner.resolve())
