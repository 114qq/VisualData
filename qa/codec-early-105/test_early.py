"""Encoding refusals should work with the standard library alone."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

BRIDGE = Path(__file__).resolve().parents[2] / "vdcode_codec_bridge.py"


class EarlyChecks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "sample.bin"
        self.target = self.root / "card.png"

    def refuse(self):
        # -I excludes the script directory and PYTHONPATH. -S disables site
        # packages. Eagerly importing the codec cannot pass this subprocess.
        res = subprocess.run([sys.executable, "-I", "-S", "-B", BRIDGE,
                              "encode", "--input", self.source, "--output", self.target],
                             cwd=self.root, capture_output=True, timeout=15)
        self.assertEqual(res.returncode, 1)
        self.assertEqual(res.stdout, b"")
        self.assertEqual(len(res.stderr.splitlines()), 1, "Expected one JSON line")
        reply = json.loads(res.stderr)
        self.assertEqual(reply["status"], "failure")
        self.assertFalse(list(self.root.glob(".vdcode-*")))
        return reply

    def test_oversize(self):
        self.source.write_bytes(b"x" * 3314)
        self.assertEqual(self.refuse()["reason"],
                         "payload is 3314 bytes; current M001 source limit is 3313")
        self.assertFalse(self.target.exists())

    def test_missing(self):
        self.assertTrue(self.refuse()["reason"])
        self.assertFalse(self.target.exists())

    def test_existing_output_takes_precedence(self):
        self.source.write_bytes(b"x" * 3314)
        self.target.write_bytes(b"keep")
        self.assertEqual(self.refuse()["code"], "output_exists")
        self.assertEqual(self.target.read_bytes(), b"keep")


if __name__ == "__main__":
    unittest.main(verbosity=2)
