"""Check the owner's packaged preview.py and serve.py without opening a real browser."""
import argparse
from contextlib import contextmanager, redirect_stdout
import errno
from http.client import BadStatusLine, HTTPConnection
from io import StringIO
from pathlib import Path
import socket
import sys
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from unittest.mock import patch


@contextmanager
def serving(http):
    thread = Thread(target=http.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True)
    thread.start()
    try:
        yield http.server_port
    finally:
        http.shutdown()
        thread.join(timeout=5)


def get(port, path):
    client = HTTPConnection("127.0.0.1", port, timeout=3)
    try:
        client.request("GET", path)
        with client.getresponse() as response:
            return response.status, response.read()
    finally:
        client.close()


class LauncherTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.web = Path(folder.name)
        self.inventory = b'{"source":"new"}'
        for key, body in (("index.html", b"current"), ("index.pck", b"pck"),
                          ("index.wasm", b"wasm"), ("INVENTORY.json", self.inventory)):
            (self.web / key).write_bytes(body)

    def test_same_build_reuses_listener_and_background_does_not_browse(self):
        with preview.server(self.web, 0) as old, serving(old) as port:
            output = StringIO()
            with patch.object(preview.webbrowser, "open") as opened, redirect_stdout(output):
                preview.launch(self.web, port, False)
                opened.assert_not_called()
                preview.launch(self.web, port, True)
                opened.assert_called_once_with(f"http://127.0.0.1:{port}/")
            self.assertEqual(output.getvalue().splitlines(), [f"http://127.0.0.1:{port}/"] * 2)
            self.assertEqual(get(port, "/"), (200, b"current"))

    def test_different_builds_serve_their_own_bytes(self):
        with preview.server(self.web, 0) as old, serving(old) as port:
            (self.web / "index.html").write_bytes(b"second")
            (self.web / "INVENTORY.json").write_bytes(b"other")
            with preview.preview_server(self.web, port) as (actual, new):
                self.assertNotEqual(actual, port)
                self.assertEqual(new.server_address, ("127.0.0.1", actual))
                with serving(new):
                    self.assertEqual(get(actual, "/"), (200, b"second"))
                    self.assertEqual(get(actual, "/INVENTORY.json"), (200, b"other"))
                    self.assertEqual(get(port, "/INVENTORY.json"), (200, self.inventory))
            self.assertEqual(get(port, "/"), (200, b"current"))

    def test_browser_opens_bound_port_after_conflict(self):
        with preview.server(self.web, 0) as old, serving(old) as port:
            (self.web / "INVENTORY.json").write_bytes(b"new")
            output = StringIO()
            with patch.object(preview.webbrowser, "open") as opened, redirect_stdout(output), \
                    patch("serve.ThreadingHTTPServer.serve_forever", side_effect=KeyboardInterrupt):
                preview.launch(self.web, port, True)
            actual_url = output.getvalue().strip()
            self.assertRegex(actual_url, r"^http://127\.0\.0\.1:[1-9][0-9]*/$")
            self.assertNotEqual(actual_url, f"http://127.0.0.1:{port}/")
            opened.assert_called_once_with(actual_url)

    def test_fallback_serves_the_assembled_package(self):
        directory = preview.ROOT / "Web"
        with preview.server(self.web, 0) as other, serving(other) as port:
            with preview.preview_server(directory, port) as (actual, http):
                self.assertNotEqual(actual, port)
                with serving(http):
                    for path in ("INVENTORY.json", "index.html", "index.pck"):
                        self.assertEqual(get(actual, "/" + path), (200, (directory / path).read_bytes()))
                    self.assertEqual(preview.probe(directory, actual), "same")
            self.assertEqual(get(port, "/"), (200, b"current"))

    def test_default_port_when_available(self):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        with preview.preview_server(self.web, port) as (actual, http):
            self.assertEqual(http.server_address, ("127.0.0.1", port))
            self.assertEqual(actual, port)

    def test_unrecognized_response_or_timeout_keeps_its_port(self):
        with preview.server(self.web, 0) as old, serving(old) as port:
            for error in (BadStatusLine("not HTTP"), TimeoutError()):
                with self.subTest(error=repr(error)), patch.object(preview, "HTTPConnection") as client:
                    client.return_value.getresponse.side_effect = error
                    self.assertEqual(preview.probe(self.web, port), "busy")
                    client.return_value.close.assert_called_once()

    def test_longer_inventory_does_not_match_by_prefix(self):
        (self.web / "INVENTORY.json").write_bytes(b"x" * 65536 + b"extra")
        with preview.server(self.web, 0) as old, serving(old) as port:
            (self.web / "INVENTORY.json").write_bytes(b"x" * 65536)
            self.assertEqual(preview.probe(self.web, port), "busy")

    def test_bind_race_retries_only_address_errors(self):
        exclusive = PermissionError(errno.EACCES, "exclusive listener")
        exclusive.winerror = 10013
        for error in (OSError(errno.EADDRINUSE, "busy"), exclusive):
            with self.subTest(error=repr(error)), patch.object(preview, "probe", return_value="free"):
                with preview.server(self.web, 0) as fallback:
                    with patch.object(preview, "server", side_effect=[error, fallback]) as create:
                        with preview.preview_server(self.web, 8105) as (port, http):
                            self.assertEqual(port, fallback.server_port)
                            self.assertIs(http, fallback)
                        self.assertEqual([c.args[1] for c in create.call_args_list], [8105, 0])

    def test_asset_error_is_not_swallowed(self):
        with patch.object(preview, "probe", return_value="free"), \
                patch.object(preview, "server", side_effect=PermissionError("assets")) as create:
            with self.assertRaises(PermissionError), preview.preview_server(self.web, 8105):
                self.fail("unreachable")
            create.assert_called_once()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("owner", type=Path)
    folder = parser.parse_args().owner.resolve()
    sys.path.insert(0, str(folder))
    import preview
    import serve

    if Path(preview.__file__).resolve() != folder / "preview.py" or Path(serve.__file__).resolve() != folder / "serve.py":
        raise RuntimeError("Expected the assembled launcher and server")
    unittest.main(argv=[sys.argv[0]], verbosity=2)
