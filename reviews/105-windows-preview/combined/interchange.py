"""#105 verify #117 sample pairs on the exact #116 preview. Run from the #116 source root."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory


def require(ok, label):
    if not ok:
        raise ValueError(label)


def run(kit, owner, port):
    web = Path.cwd() / "web"
    require(sha256((web / "browser_test.py").read_bytes()).hexdigest() ==
            "17f0c53e4b1b0902273bc7659eb16bead0ee1122a34f1f3962d33d012a197e69", "Wrong QA helper")
    sys.path.insert(0, str(web))
    from browser_test import read_input, generate, reference_read, sync_playwright

    require(0 < port < 65536, "Port")
    exe = owner / "Windows/codec/vdcode-codec.exe"
    require(sha256(exe.read_bytes()).hexdigest() ==
            "ea6f2dd6f394a5871139a5bf8b141bc7ae5fa55b3931532542412f7e2270d20b", "Codec")
    for root, expected in [(kit, "f1ae81bd6caf2e41f8066b0e5ff805cd563e17ae618f8858e7456048ac52aea4"),
                           (owner, "d732b7cef5e9d8b408bb40d77f74682ba5bc441904bd2c3ea3ad329a87b07ab8")]:
        index = (root / "SHA256SUMS").read_bytes()
        require(sha256(index).hexdigest() == expected, "Unrecognized index")
        for line in index.decode().splitlines():
            require(sha256((root / line[66:]).read_bytes()).hexdigest() == line[:64], "Content mismatch")
    with TemporaryDirectory(prefix="owner-pairs-") as tmp, sync_playwright() as pw:
        folder = Path(tmp)
        with pw.chromium.launch(channel="chrome", args=["--enable-unsafe-swiftshader"]) as browser:
            context = browser.new_context(accept_downloads=True, locale="zh-CN")
            page = context.new_page()
            page.set_default_timeout(30000)
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)[:90]))
            url = f"http://127.0.0.1:{port}/"
            for key in ("INVENTORY.json", "index.html", "index.pck", "index.wasm"):
                data = context.request.get(url + key).body()
                require(data == (owner / "Web" / key).read_bytes(), "Wrong listener")
                print("HTTP verified", key, len(data))
            page.goto(url)
            page.wait_for_selector("body[data-ready=true]")
            require(page.evaluate("() => !!navigator.serviceWorker.controller"), "No offline worker")
            context.set_offline(True)
            page.reload()
            page.wait_for_selector("body[data-ready=true]")
            sent = []
            page.on("request", lambda r: sent.append(r.method) if r.url.startswith(("http:", "https:")) else None)
            print("Web #116 offline", browser.version, "Windows #116", flush=True)
            for key in ("hello.txt", "languages.txt", "line-breaks.txt", "binary.bin",
                        "empty.bin", "one.bin", "limit.bin"):
                src = kit / key
                data = src.read_bytes()
                result = read_input(page, src.with_suffix(".png"), data, folder / ("web-" + key))
                image = folder / (src.stem + ".png")
                generate(page, src, data, image)
                reference_read(exe, image, data)
                print("EXACT", key, len(data), result["sha256"], flush=True)
            print("Network requests during 7 pairs", len(sent), "page errors", len(errors), flush=True)
            require(not sent and not errors, "Network or page error")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("kit", type=Path)
    parser.add_argument("owner", type=Path)
    parser.add_argument("port", type=int)
    args = parser.parse_args()
    run(args.kit, args.owner, args.port)
