"""Local-only compression experiment. Uses Chrome DevTools Network on the actual #116 Web files."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import gzip
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import threading
from urllib.parse import urlsplit

from split import check, digest

HERE = Path(__file__).resolve().parent
TARGETS = ("/index.wasm", "/index.js", "/index.pck", "/app.js")
TYPES = {".wasm": "application/wasm", ".pck": "application/octet-stream", ".js": "text/javascript",
         ".css": "text/css", ".html": "text/html; charset=utf-8", ".png": "image/png", ".json":"application/json"}


def prepare(site):
    check(digest(site / "INVENTORY.json") == "0dc8c0c29477972da77dd03303c0be5715647a0f769d18aa760bab090cb5367b",
          "Wrong #116 Web build")
    files = json.loads((site / "INVENTORY.json").read_bytes())["files"]
    assets = {}
    for name, expected in files.items():
        path = site / name
        check(digest(path) == expected, "Modified asset")
        if path.suffix not in TYPES:
            continue
        raw = path.read_bytes()
        enc = {"identity": raw}
        if path.suffix != ".png":
            enc["gzip"] = gzip.compress(raw, compresslevel=6, mtime=0)
            check(gzip.decompress(enc["gzip"]) == raw, "Gzip mismatch")
            enc["br"] = subprocess.run(["node", HERE / "brotli.cjs"], input=raw, capture_output=True,
                                       timeout=120, check=True).stdout
        assets["/" + name] = (TYPES[path.suffix], enc)
    return assets


def origin(assets, mode, arrivals):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            key = urlsplit(self.path).path
            name = "/index.html" if key == "/" else key
            if name not in assets:
                self.send_error(404)
                return
            mime, variants = assets[name]
            types = [s.strip() for s in self.headers.get("Accept-Encoding", "").split(",")]
            coding = mode if mode in variants and mode in types else "identity"
            data = variants[coding]
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Vary", "Accept-Encoding")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Content-Length", str(len(data)))
            if coding != "identity":
                self.send_header("Content-Encoding", coding)
            self.end_headers()
            arrivals.append(dict(asset=key, coding=coding, body_bytes=len(data),
                                 decoded=len(variants["identity"])))
            self.wfile.write(data)
    return ThreadingHTTPServer(("127.0.0.1", 0), Handler)


def direct(browser, url, assets, mode, record):
    # A separate origin visit without the worker makes the CDP network leg visible.
    # Use a fresh context after the actual app trial, never include this in cold totals.
    ctx = browser.new_context(service_workers="block")
    page = ctx.new_page()
    cdp = ctx.new_cdp_session(page)
    cdp.send("Network.enable")
    cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
    received, finished = {}, {}
    cdp.on("Network.responseReceived", lambda e: received.update({e["requestId"]:e["response"]}))
    cdp.on("Network.loadingFinished", lambda e: finished.update({e["requestId"]:e["encodedDataLength"]}))
    page.goto(url + "index.offline.html")
    result = page.evaluate("""async names => {
        const data = {};
        for (const name of names) {
            const body = await (await fetch(name, {cache:"no-store"})).arrayBuffer();
            const hash = await crypto.subtle.digest("SHA-256",body);
            data[name] = Array.from(new Uint8Array(hash), n => n.toString(16).padStart(2,"0")).join("");
        }
        return data;
    }""", list(TARGETS))
    details = {}
    for rid, response in received.items():
        key = urlsplit(response["url"]).path
        if key not in TARGETS:
            continue
        headers = {k.lower():v for k,v in response["headers"].items()}
        raw = assets[key][1]["identity"]
        size = len(assets[key][1][mode])
        check(not response.get("fromServiceWorker") and not response.get("fromDiskCache"), "Unexpected cache")
        check(rid in finished and finished[rid] >= size and int(headers["content-length"]) == size,
              "Incomplete CDP transfer")
        check(result[key] == sha256(raw).hexdigest() and headers.get("content-encoding", "identity") == mode,
              "Direct fetch mismatch")
        details[key] = dict(encoded_body=size, cdp_encoded_data_length=finished[rid],
                            decoded_bytes=len(raw), decoded_sha256=result[key])
    check(set(details) == set(TARGETS), "Missing direct probe")
    record["separate_direct_probe"] = details
    print("DIRECT", mode, "Wasm CDP encoded bytes", details["/index.wasm"]["cdp_encoded_data_length"], flush=True)
    ctx.close()


def trial(driver, assets, mode, pw, root, record):
    arrivals = record["cold_server"]
    with origin(assets, mode, arrivals) as http:
        threading.Thread(target=http.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{http.server_port}/"
        try:
            with pw.chromium.launch(channel="chrome", args=["--enable-unsafe-swiftshader"]) as browser:
                record["chrome"] = browser.version
                ctx = browser.new_context(locale="zh-CN", accept_downloads=True)
                page = ctx.new_page()
                page.set_default_timeout(75000)
                errors = []
                page.on("pageerror", lambda _: errors.append(True))
                cdp = ctx.new_cdp_session(page)
                cdp.send("Network.enable", {"maxTotalBufferSize": 150000000, "maxResourceBufferSize": 80000000})
                received, finished = {}, {}

                def observe(event):
                    r = event["response"]
                    if r["url"].startswith(url):
                        received[event["requestId"]] = r
                cdp.on("Network.responseReceived", observe)
                cdp.on("Network.loadingFinished", lambda e: finished.update({e["requestId"]: e["encodedDataLength"]}))
                page.goto(url)
                page.wait_for_selector("body[data-ready=true]")
                check(page.evaluate("() => !!navigator.serviceWorker.controller"), "Worker inactive")
                page.wait_for_timeout(450)
                check(sum(a["asset"] == "/index.wasm" for a in arrivals) == 1, "Wasm requests")
                record["cold_body_bytes"] = sum(a["body_bytes"] for a in arrivals)
                record["cold_decoded_bytes"] = sum(a["decoded"] for a in arrivals)
                for rid, response in list(received.items()):
                    name = urlsplit(response["url"]).path
                    headers = {k.lower():v for k,v in response["headers"].items()}
                    if rid not in finished:
                        continue
                    row = dict(path=name, cdp_encoded_data_length=finished[rid], status=response["status"],
                               mime=response["mimeType"], content_encoding=headers.get("content-encoding","identity"),
                               from_worker=response.get("fromServiceWorker", False))
                    record["network"].append(row)
                    if name not in TARGETS:
                        continue
                    data = cdp.send("Network.getResponseBody", {"requestId": rid})
                    raw = b64decode(data["body"]) if data["base64Encoded"] else data["body"].encode()
                    row["decoded_sha256"] = sha256(raw).hexdigest()
                    mime, variants = assets[name]
                    check(raw == variants["identity"], "Chrome decoded bytes " + name)
                    check(row["mime"] == mime and row["content_encoding"] == mode, "MIME or coding " + name)
                    check(headers["vary"] == "Accept-Encoding" and headers["cache-control"] == "no-cache",
                          "Cache headers")
                    check(int(headers["content-length"]) == len(variants[mode]), "Encoded length")
                check({row["path"] for row in record["network"] if "decoded_sha256" in row} == set(TARGETS),
                      "Missing cold Network response")
                print("COLD", mode, record["cold_body_bytes"], record["cold_decoded_bytes"], flush=True)
                record["worker_timing"] = ctx.service_workers[0].evaluate("""() =>
                    performance.getEntriesByType("resource").map(e => ({
                        path: new URL(e.name).pathname, encoded: e.encodedBodySize,
                        decoded: e.decodedBodySize, transfer: e.transferSize
                    }))""")
                mark = len(arrivals)
                ctx.set_offline(True)
                received.clear()
                page.reload()
                page.wait_for_selector("body[data-ready=true]")
                check(any(x.get("fromServiceWorker") and x["url"].endswith("/index.wasm")
                          for x in received.values()), "Wasm not served by worker")
                cached = page.evaluate("""async names => {
                    const pairs = [];
                    for (const name of names) {
                        const response = await caches.match(name);
                        if (!response) continue;
                        const hash = await crypto.subtle.digest('SHA-256', await response.arrayBuffer());
                        pairs.push([name, Array.from(new Uint8Array(hash), n => n.toString(16).padStart(2,'0')).join('')]);
                    }
                    return Object.fromEntries(pairs);
                }""", list(TARGETS))
                check(cached == {k:sha256(assets[k][1]["identity"]).hexdigest() for k in TARGETS}, "Cache differs")
                record["offline_cache"] = cached
                data = driver.FIXTURES["binary"]
                source = root / (mode + ".bin")
                source.write_bytes(data)
                image = root / (mode + ".png")
                driver.generate(page, source, data, image)
                record["offline_check"] = driver.read_input(page, image, data, root / (mode + ".out"))
                check(len(arrivals) == mark and not errors, "Server requests or page error")
                record["offline_origin_requests"] = 0
                print("PASS", mode, "four offline digests and binary round trip", flush=True)
                record["cold_server"] = list(arrivals)
                ctx.close()
                direct(browser, url, assets, mode, record)
        finally:
            http.shutdown()


def run(site, source, out):
    check(digest(source / "web/browser_test.py") ==
          "17f0c53e4b1b0902273bc7659eb16bead0ee1122a34f1f3962d33d012a197e69", "Wrong test driver")
    sys.path.insert(0, str(source / "web"))
    import browser_test
    assets = prepare(site)
    out.mkdir()
    with TemporaryDirectory() as tmp, browser_test.sync_playwright() as pw:
        for mode in ("identity", "gzip", "br"):
            r = dict(status="failed", mode=mode, cold_server=[], network=[])
            try:
                trial(browser_test, assets, mode, pw, Path(tmp), r)
                r["status"] = "passed"
            finally:
                (out / (mode+".json")).write_bytes((json.dumps(r,indent=2)+"\n").encode())


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for name in ("site", "source", "out"):
        parser.add_argument(name, type=Path)
    run(**vars(parser.parse_args()))
