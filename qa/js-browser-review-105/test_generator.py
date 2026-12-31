"""Check the fixture generator in disposable trees, including optimized Python."""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

A0 = Path(__file__).resolve().parents[2] / "research/A0"
GENERATOR = Path("interop/generate_python_boundary_vectors.py")
FIXTURE = Path("interop/javascript/python-boundary-vectors.json")


class GeneratorTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / FIXTURE).parent.mkdir(parents=True)
        for file in (GENERATOR, "verify.py", "vectors.json"):
            shutil.copyfile(A0 / file, self.root / file)

    def generate(self, optimized):
        flags = ["-O"] if optimized else []
        return subprocess.run([sys.executable, "-I", "-B", *flags, str(self.root / GENERATOR)],
                              capture_output=True, text=True, timeout=30)

    def test_exact_output(self):
        wanted = (A0 / FIXTURE).read_bytes()
        for optimized in (False, True):
            with self.subTest(optimized=optimized):
                out = self.root / FIXTURE
                out.write_bytes(b"old")
                result = self.generate(optimized)
                self.assertEqual(result.returncode, 0, result.stderr)
                actual = out.read_bytes()
                print(f"optimized={optimized} bytes={len(actual)} sha256={hashlib.sha256(actual).hexdigest()}")
                self.assertEqual(actual, wanted)

    def test_rejects_changed_reference_without_replacing_output(self):
        source = self.root / "vectors.json"
        compact = json.loads(source.read_bytes())
        compact["cases"][0]["header"] = "ff" * 14
        source.write_bytes(json.dumps(compact).encode("utf-8"))
        for optimized in (False, True):
            with self.subTest(optimized=optimized):
                out = self.root / FIXTURE
                out.write_bytes(b"last good output")
                result = self.generate(optimized)
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertNotIn("PASS", result.stdout)
                self.assertIn("header", result.stderr)
                self.assertEqual(out.read_bytes(), b"last good output")


if __name__ == "__main__":
    unittest.main(verbosity=2)
