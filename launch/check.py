"""Exercise the generated site on loopback. No external requests or real user data."""
import argparse
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

from build import LABELS, PAGES, REPO, ROOT


class Static(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def links(page, origin, anchors, destinations, external):
    for url in page.locator("a, link, img, script").evaluate_all(
            "nodes => nodes.map(n => n.href || n.src)"):
        parsed = urlsplit(url)
        if url.startswith(REPO + "/") or url == REPO:
            external.add(url)
        else:
            require(url.startswith(origin + "/"), f"Unexpected origin {url}")
            destinations.append((parsed.path, parsed.fragment))
    ids = page.locator("[id]").evaluate_all("nodes => nodes.map(n => n.id)")
    require(len(ids) == len(set(ids)), f"Duplicate ids {page.url}")
    anchors[urlsplit(page.url).path] = set(ids)


def packages(page, active, builds):
    for name, build in builds.items():
        card = page.locator("#" + name)
        href = card.locator("[data-artifact]").get_attribute("href")
        run = f"{REPO}/actions/runs/{build['run']}"
        target = run + (f"/artifacts/{build['id']}" if name in active else "")
        require(href == target, f"Expected {target}, got {href}")
        for key in ("sha256", "source"):
            require(build[key] in card.inner_text(), f"Missing {key}")


def exercise(browser, origin, args):
    failures, destinations = [], []
    anchors, external = {}, set()
    context = browser.new_context(accept_downloads=True)
    page = context.new_page()
    page.on("pageerror", lambda error: failures.append(str(error)))
    page.on("response", lambda r: failures.append(r.url) if r.status >= 400 else None)

    def local_only(route):
        if route.request.url.startswith(origin + "/"):
            route.continue_()
        else:
            failures.append(route.request.url)
            route.abort()

    page.route("**/*", local_only)
    builds = json.loads((args.site / "builds.json").read_text(encoding="utf8"))
    require(all(builds.values()), "Supply the two verified artifact records at build time")
    expiries = {name: build["expires"] for name, build in builds.items()}
    first = min(expiries.values())
    page.add_init_script(f"Date.now = () => Date.parse('{first}') - 1000")
    count = 0
    for lang in LABELS:
        base = origin + ("/" if lang == "zh-CN" else "/en/")
        for slug in PAGES:
            require(page.goto(base + slug + ".html").ok, slug)
            require(page.locator("html").get_attribute("lang") == lang, "language")
            require(page.locator("main h1").count() == 1, "title")
            require(not page.locator("img:not([alt]), form, input, iframe").count(), "content")
            require(page.evaluate("Array.from(document.images).every(i => i.naturalWidth)"), "images")
            links(page, origin, anchors, destinations, external)
            for width, height in [(1360, 900), (390, 844), (320, 640)]:
                page.set_viewport_size({"width": width, "height": height})
                require(page.evaluate("document.documentElement.scrollWidth <= innerWidth"),
                        f"Overflow at {width} on {page.url}")
                if slug == "index" and width != 320:
                    page.screenshot(path=args.results / f"{lang}-{width}.png", full_page=True)
                count += 1
            if slug == "index":
                actions = page.locator(".hero .actions a").evaluate_all(
                    "links => links.map(a => a.getAttribute('href'))")
                require(actions == ["guide.html#web", "downloads.html#windows"], "Platform routes")
                require("3,313" in page.locator(".hero").inner_text(), "Payload limit before trial")
                require(not page.evaluate("""() => performance.getEntriesByType("resource")
                    .some(entry => /\\.(wasm|pck)($|[?#])/.test(entry.name))"""), "App loaded by landing page")
                page.keyboard.press("Tab")
                require(page.locator(".skip:focus").count(), "keyboard skip")
                page.keyboard.press("Tab")
                require(page.locator(".brand:focus").count(), "keyboard brand")
                page.keyboard.press("Shift+Tab")
                page.keyboard.press("Enter")
                page.wait_for_url("**/index.html#main", timeout=5000)
                require(page.locator("main:focus").count(), "skip destination")
            if slug == "start":
                for asset in ("hello.txt", "hello.png"):
                    with page.expect_download() as event:
                        page.locator(f'[download="{asset}"]').click()
                    data = event.value.path().read_bytes()
                    require(data == (ROOT / "assets" / asset).read_bytes(), asset)
                    if asset.endswith(".txt"):
                        require(sha256(data).hexdigest() in page.inner_text("main"), "sample digest")
            if slug == "downloads":
                packages(page, {"windows", "web"}, builds)
            if slug == "faq":
                second = page.locator("summary").nth(1)
                second.focus()
                page.keyboard.press("Enter")
                require(page.locator("details[open]").count() == 2, "keyboard FAQ")
            page.locator(".lang").click()
            page.wait_for_load_state("load")
            other = "en" if lang == "zh-CN" else "zh-CN"
            require(page.locator("html").get_attribute("lang") == other
                    and page.url.endswith("/" + slug + ".html"), "language switch")
    for path, anchor in destinations:
        require(path in anchors or (args.site / path.lstrip("/")).is_file(), path)
        if anchor:
            require(anchor in anchors.get(path, ()), path + "#" + anchor)
    for boundary in sorted(set(expiries.values())):
        active = {name for name, expiry in expiries.items() if expiry > boundary}
        check_page = context.new_page()
        check_page.on("pageerror", lambda error: failures.append(str(error)))
        check_page.route("**/*", local_only)
        check_page.add_init_script(f"Date.now = () => Date.parse('{boundary}')")
        for prefix in ("/", "/en/"):
            check_page.goto(origin + prefix + "downloads.html")
            packages(check_page, active, builds)
        check_page.close()
    require(not failures, failures)
    require(not page.context.cookies(), "cookies")
    print(args.engine, browser.version, count, "layouts", len(destinations), "local references")
    print("PASS switch, skip, FAQ, sample downloads, hashes, expiry, no external page requests")
    print("External targets for separate verification", *sorted(external), sep="\n")


def main(args):
    args.results.mkdir(parents=True, exist_ok=False)
    handler = partial(Static, directory=str(args.site))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as http, sync_playwright() as pw:
        Thread(target=http.serve_forever, daemon=True).start()
        options = {"channel": "chrome"} if args.chrome else {}
        browser = getattr(pw, args.engine).launch(**options)
        try:
            exercise(browser, f"http://127.0.0.1:{http.server_port}", args)
        finally:
            browser.close()
            http.shutdown()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    parser.add_argument("results", type=Path)
    parser.add_argument("engine", choices=["chromium", "webkit", "firefox"])
    parser.add_argument("--chrome", action="store_true", help="Use installed Chrome for chromium")
    main(parser.parse_args())
