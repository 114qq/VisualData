"""Early rejections must leave the user's files untouched and never start an unchecked codec."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from prepare import INDEX, codec, digest, prepare, verify_samples


class GuardTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_existing_output_unchanged(self):
        destination = self.root / "samples"
        destination.mkdir()
        original = destination / "hello.txt"
        original.write_bytes(b"keep me")
        with self.assertRaisesRegex(ValueError, "new output"):
            prepare(self.root, self.root, destination)
        self.assertEqual(original.read_bytes(), b"keep me")

    def test_changed_dependency_rejected_before_launch(self):
        win = self.root / "Windows"
        win.mkdir()
        source = win / "SOURCE_COMMIT.txt"
        source.write_bytes(b"test")
        dependency = win / "data.bin"
        dependency.write_bytes(b"initial")
        index = "".join(f"{digest(p.read_bytes())}  Windows/{p.name}\n" for p in (source, dependency)).encode()
        (self.root / "SHA256SUMS").write_bytes(index)
        with patch.dict(INDEX, {"test": digest(index)}):
            dependency.write_bytes(b"altered")
            with self.assertRaisesRegex(ValueError, "file mismatch"):
                codec(self.root)
            (win / "unexpected").write_bytes(b"")
            with self.assertRaisesRegex(ValueError, "file set"):
                codec(self.root)
        with self.assertRaisesRegex(ValueError, "Wrong owner"):
            codec(self.root)

    def test_self_consistent_partial_kit_is_rejected(self):
        sample = self.root / "hello.txt"
        sample.write_bytes(b"not a reviewed fixture")
        index = f"{digest(sample.read_bytes())}  hello.txt\n"
        (self.root / "SHA256SUMS").write_bytes(index.encode())
        with self.assertRaisesRegex(ValueError, "Unexpected kit index"):
            verify_samples(self.root)


if __name__ == "__main__":
    unittest.main()
