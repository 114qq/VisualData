from __future__ import annotations

import base64
import os
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

EXPECTED_TEXT = bytes.fromhex("efbbbf") + "Browser file adapter / UTF-8 ✓\r\nsecond line\n".encode("utf-8")
DECODED_TEXT = bytes.fromhex("efbbbf") + "Browser decode / UTF-8 ✓\r\nsecond line\n".encode("utf-8")
IMAGE_FIXTURE = os.environ["WEB_BROWSER_FIXTURE"]
EMPTY_IMAGE_FIXTURE = os.environ["WEB_EMPTY_IMAGE_FIXTURE"]
SMOKE_URL = "http://127.0.0.1:8765/index.html"
RELEASE_URL = "http://127.0.0.1:8766/index.html"


def wait_for_app(page, browser_name: str, errors: list[str]) -> None:
    page.on("pageerror", lambda error: errors.append("pageerror: " + str(error)))
    page.on("console", lambda message: errors.append("console error: " + message.text) if message.type == "error" else None)
    page.on("requestfailed", lambda request: errors.append("request failed: " + request.url + " / " + str(request.failure)))
    response = page.goto(SMOKE_URL, wait_until="domcontentloaded", timeout=120000)
    assert response and response.status == 200
    try:
        page.wait_for_function(
            "typeof window.__vdcodeRequestFile === 'function' && "
            "typeof window.__vdcodeFileCallback === 'function' && "
            "typeof window.__vdcodeRequestSaveForSmoke === 'function'",
            timeout=60000,
        )
        page.wait_for_function(
            "document.querySelector('canvas') && document.querySelector('canvas').width > 0",
            timeout=60000,
        )
    except Exception:
        page.screenshot(path=f"{browser_name}-startup-failure.png", full_page=True)
        print(f"{browser_name} startup diagnostics: title={page.title()!r}", flush=True)
        print(f"{browser_name} startup diagnostics: canvas={page.locator('canvas').count()}", flush=True)
        print(f"{browser_name} startup diagnostics: body={page.locator('body').inner_text()[:1200]!r}", flush=True)
        print(f"{browser_name} startup diagnostics: userAgent={page.evaluate('navigator.userAgent')!r}", flush=True)
        print(f"{browser_name} startup diagnostics: errors={errors!r}", flush=True)
        raise


def check_picker_lifecycle(page) -> None:
    page.evaluate("""
    () => {
        const openFile = window.__vdcodeOpenFile;
        const requests = [];
        window.__vdcodeOpenFile = (_purpose, _accept, _maxBytes, request) => requests.push(request);
        try {
            window.__vdcodeRequestFile("import_text");
            window.__vdcodeRequestFile("import_text");
            if (requests.length !== 1) throw new Error("Overlapping picker request opened");
            const first = requests[0];
            window.__vdcodeFileCallback("cancelled", "import_text", "", "", null, first);
            window.__vdcodeRequestFile("import_text");
            const second = requests[1];
            if (requests.length !== 2 || first === second) throw new Error("Picker did not reopen");
            window.__vdcodeFileCallback("selected", "import_text", "stale.txt", "", new Uint8Array([65]).buffer, first);
            if (window.__vdcodeFileAdapterStatus !== "cancelled") throw new Error("Accepted a stale result");
            window.__vdcodeFileCallback("selected", "import_text", "current.txt", "", new Uint8Array([66, 67]).buffer, second);
            if (window.__vdcodeFileAdapterStatus !== "selected" || window.__vdcodeFileAdapterBytes !== 2) {
                throw new Error("Current result was not accepted");
            }
        } finally {
            window.__vdcodeOpenFile = openFile;
        }
    }
    """)


def install_save_click(page) -> None:
    page.evaluate("""
    () => {
        const button = document.createElement("button");
        button.id = "vdcode-save-smoke";
        button.textContent = "Save exact bytes smoke";
        button.style.position = "fixed";
        button.style.top = "8px";
        button.style.right = "8px";
        button.style.zIndex = "99999";
        button.addEventListener("click", () => window.__vdcodeRequestSaveForSmoke());
        document.body.appendChild(button);
    }
    """)


def canvas_control_position(page, action: str) -> tuple[float, float]:
    page.evaluate("""
    action => {
        delete window.__vdcodeSmokeSaveX;
        delete window.__vdcodeSmokeSaveY;
        window.__vdcodeRequestSaveForSmoke(action);
    }
    """, action)
    page.wait_for_function(
        "Number.isFinite(window.__vdcodeSmokeSaveX) && Number.isFinite(window.__vdcodeSmokeSaveY)",
        timeout=10000,
    )
    x, y = page.evaluate("[window.__vdcodeSmokeSaveX, window.__vdcodeSmokeSaveY]")
    box = page.locator("canvas").bounding_box()
    assert box and 0 < x < 1 and 0 < y < 1
    return box["x"] + box["width"] * x, box["y"] + box["height"] * y


def click_canvas_save(page) -> None:
    canvas = page.locator("canvas")
    canvas.focus()
    page.keyboard.press("Escape")  # Dismiss the earlier text-import note.
    page.mouse.click(*canvas_control_position(page, "canvas"))


def read_state(page) -> dict:
    return page.evaluate("""() => {
        window.__vdcodeRequestSaveForSmoke("read-state");
        return JSON.parse(window.__vdcodeSmokeReadState);
    }""")


def check_read_inspector(page) -> None:
    grid_position = canvas_control_position(page, "read-grid")
    assert read_state(page) == dict(visible=True, grid=64, overlay=True, save_disabled=False, text_empty=False)
    page.screenshot(path="web-read-grid.png", full_page=True)
    page.mouse.click(*grid_position)
    page.wait_for_function("""() => {
        window.__vdcodeRequestSaveForSmoke("read-state");
        return !JSON.parse(window.__vdcodeSmokeReadState).overlay;
    }""", timeout=10000)
    print("Chromium Read: PASS (verified G64 region, real canvas Grid toggle)")


def check_rejected_read(page) -> None:
    blank_png = page.evaluate("""() => {
        const image = document.createElement("canvas");
        image.width = image.height = 160;
        const ctx = image.getContext("2d");
        ctx.fillStyle = "#ffffff";
        ctx.fillRect(0, 0, 160, 160);
        return image.toDataURL("image/png").split(",")[1];
    }""")
    with page.expect_file_chooser(timeout=30000) as chooser:
        page.evaluate("window.__vdcodeRequestFile('decode_image')")
    chooser.value.set_files({"name": "blank.png", "mimeType": "image/png", "buffer": base64.b64decode(blank_png)})
    page.wait_for_function("window.__vdcodeWebDecodeStatus === 'failed'", timeout=30000)
    assert read_state(page) == dict(visible=True, grid=0, overlay=False, save_disabled=True, text_empty=True)
    page.screenshot(path="web-read-rejected.png", full_page=True)
    print("Chromium Read: PASS (blank raster retained, previous text, grid and Save cleared)")


def check_card_inspector(page) -> None:
    page.locator("canvas").focus()
    page.keyboard.press("Escape")
    download_at = canvas_control_position(page, "preview")
    image_at = canvas_control_position(page, "preview-canvas")
    initial_zoom = page.evaluate("window.__vdcodeSmokeInspectorZoom")
    assert isinstance(initial_zoom, (int, float)) and initial_zoom > 0
    page.mouse.move(*image_at)
    page.mouse.wheel(0, -120)
    page.wait_for_function("initial => window.__vdcodeSmokeInspectorZoom > initial", arg=initial_zoom, timeout=10000)
    page.screenshot(path="web-inspector-preview.png", full_page=True)

    with tempfile.TemporaryDirectory(prefix="vdcode-inspector-") as temporary:
        card = Path(temporary) / "preview.png"
        with page.expect_download(timeout=30000) as png_download:
            page.mouse.click(*download_at)
        assert png_download.value.suggested_filename == "vdcode.png"
        png_download.value.save_as(str(card))
        assert card.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")

        with page.expect_file_chooser(timeout=30000) as image_chooser:
            page.evaluate("window.__vdcodeRequestFile('decode_image')")
        image_chooser.value.set_files(str(card))
        page.wait_for_function(
            "size => window.__vdcodeWebDecodeStatus === 'verified' && window.__vdcodeWebDecodedBytes === size",
            arg=len(EXPECTED_TEXT), timeout=30000,
        )
        check_read_inspector(page)
        with page.expect_download(timeout=30000) as recovered_download:
            click_canvas_save(page)
        recovered = Path(temporary) / "recovered.bin"
        recovered_download.value.save_as(str(recovered))
        assert recovered.read_bytes() == EXPECTED_TEXT
        check_rejected_read(page)
    print("Chromium card inspector: PASS (canvas zoom, PNG download, original bytes recovered)")


def run_browser(browser_type, browser_name: str) -> None:
    launch_args = ["--use-gl=swiftshader", "--disable-dev-shm-usage"] if browser_name == "chromium" else []
    browser = None
    context = None
    firefox_profile = None
    errors: list[str] = []
    try:
        if browser_name == "firefox":
            firefox_profile = tempfile.TemporaryDirectory(prefix="vdcode-firefox-profile-")
            context = browser_type.launch_persistent_context(
                user_data_dir=firefox_profile.name,
                headless=False,
                viewport={"width": 1100, "height": 820},
                accept_downloads=True,
                env={
                    **os.environ,
                    "LIBGL_ALWAYS_SOFTWARE": "1",
                    "MOZ_WEBRENDER": "1",
                    "MOZ_WEBRENDER_SOFTWARE": "1",
                },
                firefox_user_prefs={
                    "webgl.disabled": False,
                    "webgl.force-enabled": True,
                    "webgl.enable-webgl2": True,
                    "webgl.disable-fail-if-major-performance-caveat": True,
                    "gfx.webrender.all": True,
                    "gfx.webrender.software": True,
                    "layers.acceleration.force-enabled": True,
                },
            )
        else:
            browser = browser_type.launch(
                headless=browser_name == "chromium",
                args=launch_args,
                env={**os.environ, "LIBGL_ALWAYS_SOFTWARE": "1"},
            )
            context = browser.new_context(
                viewport={"width": 1100, "height": 820},
                accept_downloads=True,
            )
        picker_page = context.new_page()
        try:
            wait_for_app(picker_page, browser_name, errors)
            check_picker_lifecycle(picker_page)
        finally:
            picker_page.close()
        print(f"{browser_name} picker lifecycle: PASS (overlap, cancel, reopen, stale callback)")

        page = context.new_page()
        wait_for_app(page, browser_name, errors)

        with page.expect_file_chooser(timeout=30000) as chooser_info:
            page.evaluate("window.__vdcodeRequestFile('import_text')")
        chooser_info.value.set_files({
            "name": "browser-smoke.txt",
            "mimeType": "text/plain",
            "buffer": EXPECTED_TEXT,
        })
        page.wait_for_function(
            "size => window.__vdcodeFileAdapterStatus === 'selected' && "
            "window.__vdcodeFileAdapterPurpose === 'import_text' && "
            "window.__vdcodeFileAdapterBytes === size",
            arg=len(EXPECTED_TEXT),
            timeout=30000,
        )
        if browser_name == "chromium":
            check_card_inspector(page)

        with page.expect_file_chooser(timeout=30000) as image_chooser:
            page.evaluate("window.__vdcodeRequestFile('decode_image')")
        image_chooser.value.set_files(IMAGE_FIXTURE)
        page.wait_for_function(
            "size => window.__vdcodeFileAdapterStatus === 'selected' && "
            "window.__vdcodeFileAdapterPurpose === 'decode_image' && "
            "window.__vdcodeFileAdapterBytes === size",
            arg=Path(IMAGE_FIXTURE).stat().st_size,
            timeout=30000,
        )
        page.wait_for_function(
            "size => window.__vdcodeWebDecodeStatus === 'verified' && "
            "window.__vdcodeWebDecodedBytes === size",
            arg=len(DECODED_TEXT),
            timeout=30000,
        )

        install_save_click(page)
        with tempfile.TemporaryDirectory(prefix=f"vdcode-{browser_name}-") as temporary:
            recovered_path = Path(temporary) / "recovered.bin"
            with page.expect_download(timeout=30000) as download_info:
                if browser_name == "chromium":
                    click_canvas_save(page)
                else:
                    page.locator("#vdcode-save-smoke").click()
            download_info.value.save_as(str(recovered_path))
            assert recovered_path.read_bytes() == DECODED_TEXT
            if browser_name == "chromium":
                print("Chromium canvas Save click: PASS (exact recovered bytes)")

            with page.expect_file_chooser(timeout=30000) as empty_image_chooser:
                page.evaluate("window.__vdcodeRequestFile('decode_image')")
            empty_image_chooser.value.set_files(EMPTY_IMAGE_FIXTURE)
            page.wait_for_function(
                "size => window.__vdcodeFileAdapterStatus === 'selected' && "
                "window.__vdcodeFileAdapterPurpose === 'decode_image' && "
                "window.__vdcodeFileAdapterBytes === size",
                arg=Path(EMPTY_IMAGE_FIXTURE).stat().st_size,
                timeout=30000,
            )
            page.wait_for_function(
                "window.__vdcodeWebDecodeStatus === 'verified' && "
                "window.__vdcodeWebDecodedBytes === 0",
                timeout=30000,
            )
            empty_path = Path(temporary) / "empty.bin"
            with page.expect_download(timeout=30000) as empty_download_info:
                page.locator("#vdcode-save-smoke").click()
            empty_download_info.value.save_as(str(empty_path))
            assert empty_path.read_bytes() == b""

        if browser_name == "chromium":
            page.screenshot(path="web-browser-smoke.png", full_page=True)

        release_page = context.new_page()
        release_page.on("pageerror", lambda error: errors.append("release pageerror: " + str(error)))
        release_page.on("console", lambda message: errors.append("release console error: " + message.text) if message.type == "error" else None)
        release_response = release_page.goto(RELEASE_URL, wait_until="domcontentloaded", timeout=120000)
        assert release_response and release_response.status == 200
        release_page.wait_for_function(
            "typeof window.__vdcodeRequestFile === 'function' && "
            "typeof window.__vdcodeFileCallback === 'function'",
            timeout=120000,
        )
        release_page.wait_for_function(
            "document.querySelector('canvas') && document.querySelector('canvas').width > 0",
            timeout=120000,
        )
        assert release_page.evaluate("typeof window.__vdcodeRequestSaveForSmoke") == "undefined"
        if errors:
            raise AssertionError(f"{browser_name} JavaScript errors: " + "; ".join(errors))

        print(
            f"Web browser {browser_name}: PASS "
            f"(49-byte text import; {len(DECODED_TEXT)}-byte exact decode/download; zero-byte download; Release smoke hook absent)",
            flush=True,
        )
    finally:
        if context is not None:
            context.close()
        if browser is not None:
            browser.close()
        if firefox_profile is not None:
            firefox_profile.cleanup()


def main() -> None:
    with sync_playwright() as playwright:
        for browser_name in ("chromium", "firefox", "webkit"):
            run_browser(getattr(playwright, browser_name), browser_name)


if __name__ == "__main__":
    main()
