"""Negative controls for the #105 evidence checks. All changed inputs are temporary copies."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import json
import unittest
from unittest.mock import patch

import split
import verify


class Controls(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.out = Path(directory.name)
        evidence = copytree(verify.ROOT, self.out / "evidence")
        root = patch.object(verify, "ROOT", evidence)
        root.start()
        self.addCleanup(root.stop)

    def test_wrong_source(self):
        source = self.out / "wrong.zip"
        source.write_bytes(b"unverified")
        with self.assertRaisesRegex(ValueError, "Wrong owner ZIP"):
            split.run(source, self.out / "must-not-extract")
        self.assertFalse((self.out / "must-not-extract").exists())

    def test_different_same_length_source(self):
        source = self.out / "wrong.zip"
        with source.open("wb") as f:
            f.truncate(318342138)
        with self.assertRaisesRegex(ValueError, "Wrong owner ZIP"):
            split.run(source, self.out / "must-not-extract")
        self.assertFalse((self.out / "must-not-extract").exists())

    def change(self, name, edit, check):
        data = verify.read(name)
        edit(data)
        (verify.ROOT / name).write_text(json.dumps(data), encoding="utf8")
        with redirect_stdout(StringIO()):
            files = verify.inventory()
            with self.assertRaises(ValueError):
                check(files)

    def test_cached_wasm_bytes(self):
        self.change("network2/br.json", lambda d: d["offline_cache"].pop("/index.wasm"), verify.network)

    def test_incomplete_network_capture(self):
        self.change("network2/gzip.json", lambda d: d["cold_server"].pop(), verify.network)

    def test_wrong_windows_reference(self):
        self.change("paired/results/firefox.json", lambda d: d.update(codec_sha256="0" * 64), verify.qa)

    def test_wrong_recovered_file(self):
        self.change("owner/results/webkit-mobile.json", lambda d: d["runs"][1].update(sha256="0" * 64), verify.qa)


if __name__ == "__main__":
    unittest.main(verbosity=2)
