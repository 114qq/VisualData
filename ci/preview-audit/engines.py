"""Read the notice database of the two release engines. Use disposable app packs."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import subprocess
import tempfile
from threading import Thread

from playwright.sync_api import sync_playwright

PROBE = Path(__file__).resolve().parent / "probe"


def execute(args, cwd):
    env = dict(os.environ, APPDATA=str(cwd), LOCALAPPDATA=str(cwd))
    p = subprocess.run(args, cwd=cwd, env=env, timeout=75, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
    if p.returncode or "ERROR:" in p.stdout:
        raise RuntimeError(f"{Path(args[0]).name} returned {p.returncode}\n{p.stdout}")
    return p.stdout.splitlines()


def parse(lines):
    prefix = "VDCODE_NOTICE "
    record, = [row[len(prefix):] for row in lines if row.startswith(prefix)]
    return json.loads(record)


def web_engine(assets, chrome):
    requests, errors = [], []

    # Chromium audio worklet fetches can bypass Playwright request interception.
    # Serve only the pinned runtime and our probe on an ephemeral loopback port.
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            name = self.path[1:]
            if name not in assets:
                errors.append("Unexpected resource: " + self.path)
                self.send_error(404)
                return
            requests.append(name)
            mime = {".html": "text/html", ".pck": "application/octet-stream",
                    ".js": "text/javascript", ".wasm": "application/wasm"}
            self.send_response(200)
            self.send_header("Content-Type", mime[Path(name).suffix])
            self.send_header("Content-Length", str(len(assets[name])))
            self.end_headers()
            self.wfile.write(assets[name])

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as http, sync_playwright() as pw:
        origin = f"http://127.0.0.1:{http.server_port}/"

        def local(route):
            if route.request.url.startswith(origin):
                route.continue_()
            else:
                errors.append("Unexpected remote request")
                route.abort()

        browser = pw.chromium.launch(channel="chrome" if chrome else None,
                                     args=["--enable-unsafe-swiftshader"])
        version = browser.version
        context = browser.new_context(service_workers="block")
        context.route("**/*", local)
        page = context.new_page()
        page.on("pageerror", lambda error: errors.append(str(error)))
        Thread(target=http.serve_forever, daemon=True).start()
        try:
            page.goto(origin + "probe.html")
            page.wait_for_function("window.result && result.code !== undefined", timeout=30000)
            result = page.evaluate("result")
        finally:
            browser.close()
            http.shutdown()
    required = {"index.pck", "index.js", "index.wasm"}
    if errors or result["code"] != 0 or not required.issubset(requests) or result["errors"]:
        raise RuntimeError(f"Web probe failed {errors!r} {result!r}")
    return parse(result["output"]), version, sorted(requests), result["errors"]


def measure(godot, chrome, read):
    with tempfile.TemporaryDirectory(prefix="vd105-") as tmp:
        cwd = Path(tmp)
        pack = cwd / "VDCodePrompt.pck"
        execute([godot, "--headless", "--path", PROBE, "--script", "res://pack.gd",
                 "--", pack], cwd)
        for name in ("VDCodePrompt.exe", "VDCodePrompt.console.exe"):
            (cwd / name).write_bytes(read("Windows/" + name))
        windows = parse(execute([cwd / "VDCodePrompt.console.exe", "--headless",
                                 "--quit-after", "24"], cwd))
        assets = {name: read("Web/" + name) for name in (
            "index.js", "index.wasm", "index.audio.worklet.js", "index.audio.position.worklet.js")}
        assets["index.pck"] = pack.read_bytes()
        assets["probe.html"] = (PROBE / "probe.html").read_bytes()
        web, version, requests, warnings = web_engine(assets, chrome)
    return dict(Windows=windows, Web=web, browser=version, requests=requests, stderr=warnings)
