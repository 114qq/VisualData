"""Exercise the research encoder in real browser engines against pinned Python A0."""
import argparse
import hashlib
import json
import random
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.metadata import version
from pathlib import Path

import cv2
import numpy as np
from playwright.sync_api import sync_playwright

A0 = Path(__file__).resolve().parents[2] / "research/A0"
JS = A0 / "interop/javascript"
sys.path.insert(0, str(A0))
import experiment
import verify

LIMITS = {64: 191, 96: 637, 128: 1306, 192: 3313}
SEED = 20261231
ENCODE = """async ({grid, profile, data, subview}) => {
    const {encodeM001, toHex} = window.codec;
    const input = subview ? Uint8Array.from([9, ...data, 9]).subarray(1, 1 + data.length)
                          : Uint8Array.from(data).buffer;
    const pending = encodeM001(input, {grid, profile});
    (subview ? input : new Uint8Array(input)).fill(42);
    const r = await pending;
    return {g: r.grid, profile: r.profile, payload: toHex(r.payload), header: toHex(r.header),
            frame: toHex(r.frame), codewords: r.codewords.map(b => toHex(b)),
            interleaved: toHex(r.interleaved), placed: toHex(r.placed),
            a: r.multiplier, header_slots: r.headerSlots, matrix: r.matrix,
            matrix_sha256: r.matrixSha256};
}"""
REJECT = """async limits => {
    const {encodeM001, getM001Parameters} = window.codec;
    const checks = [];
    for (const [g, max] of Object.entries(limits)) {
        for (const profile of [1, 3]) {
            checks.push([() => encodeM001(new Uint8Array(max + 1), {grid: +g, profile}), /capacity/]);
        }
    }
    checks.push([() => encodeM001(new Uint8Array(), {grid: 65}), /grid/],
                [() => encodeM001(new Uint8Array(), {grid: 64, profile: 4}), /profile/],
                [() => encodeM001("invalid"), /Uint8Array|ArrayBuffer/],
                [() => getM001Parameters(64, 2), /profile/]);
    for (const [run, reason] of checks) {
        try { await run(); } catch (e) { if (reason.test(e.message)) continue; throw e; }
        throw Error("unexpected acceptance for " + reason);
    }
    return checks.length;
}"""


def cases():
    compact = json.loads((A0 / "vectors.json").read_bytes())["cases"]
    boundary = json.loads((JS / "python-boundary-vectors.json").read_bytes())["vectors"]
    pairs = [(g, p) for g in LIMITS for p in (1, 3)]
    expected = {(g, p, n) for g, p in pairs for n in (0, 1, LIMITS[g] - 1, LIMITS[g])}
    if len(compact) != 3 or len(boundary) != 32 or {tuple(row[:3]) for row in boundary} != expected:
        raise ValueError("Incomplete fixture coverage")
    for c in compact:
        yield c["g"], c["profile"], bytes.fromhex(c["payload"]), c["matrix_sha256"]
    for g, p, n, *rest in boundary:
        yield g, p, bytes((i * 73 + 19) & 255 for i in range(n)), rest[-1]
    rng = random.Random(SEED)
    for g, p in pairs:
        yield g, p, rng.randbytes(rng.randrange(2, LIMITS[g] - 1)), None


def check(page, url, records):
    page.goto(url)
    if not page.evaluate("""async () => {
        window.codec = await import('/encoder.mjs');
        return !!(isSecureContext && crypto.subtle && window.TextEncoder);
    }"""):
        raise RuntimeError("missing secure context, Web Crypto or TextEncoder")
    nrows = nblocks = 0
    for i, (data, ref) in enumerate(records):
        actual = page.evaluate(ENCODE, dict(grid=ref["g"], profile=ref["profile"],
                                            data=list(data), subview=bool(i % 2)))
        different = [key for key in ref if actual.get(key) != ref[key]]
        if different:
            raise ValueError(f"case {i}, mismatch in {different}")
        cells = np.array([list(map(int, line)) for line in actual["matrix"]], dtype=np.int8)
        if experiment.decode(cells) != data:
            raise ValueError(f"case {i}, Python readback failed")
        nrows += len(actual["matrix"])
        nblocks += len(actual["codewords"])
    rejected = page.evaluate(REJECT, {str(g): n for g, n in LIMITS.items()})
    if rejected != 12:
        raise ValueError("negative coverage")
    print(f"PASS {len(records)} full comparisons + Python readbacks, {nrows} rows, "
          f"{nblocks} codewords, {rejected} expected rejections")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--module", type=Path, default=JS / "m001-rev0-encoder.mjs")
    module = parser.parse_args().module.read_bytes()
    print("python", sys.version.split()[0], "playwright", version("playwright"),
          "numpy", np.__version__, "cv2", cv2.__version__, "seed", SEED)
    print("module sha256", hashlib.sha256(module).hexdigest())
    records = []
    for g, p, data, digest in cases():
        ref = verify.encode(g, p, data)
        if digest is not None and digest != ref["matrix_sha256"]:
            raise ValueError("pinned matrix mismatch")
        records.append((data, ref))

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            routes = {"/": ("text/html", b"<!doctype html><title>A0</title>"),
                      "/encoder.mjs": ("text/javascript", module)}
            if self.path not in routes:
                self.send_error(404)
                return
            mime, contents = routes[self.path]
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(contents)))
            self.end_headers()
            self.wfile.write(contents)

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server, sync_playwright() as pw:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            for engine, channel in ((pw.chromium, "chrome"), (pw.firefox, None), (pw.webkit, None)):
                browser = engine.launch(channel=channel)
                try:
                    print(channel or engine.name, browser.version)
                    check(browser.new_page(), f"http://127.0.0.1:{server.server_port}/", records)
                finally:
                    browser.close()
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    main()
