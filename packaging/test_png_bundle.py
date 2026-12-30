"""Packaging controls for #105. Fixtures are small and never shipped."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import compare_png_builds as builds
import vdcode_png_bundle as bundle


class BundleTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.plugin = self.root / "input"
        self.plugin.write_bytes(b"fixture")
        self.digest = sha256(b"fixture").hexdigest()

    @patch("sys.platform", "win32")
    def test_only_exact_reviewed_entry(self):
        other = [(key, str(self.plugin), "BINARY") for key in (
            "cv2/cv2.pyd", "extra/" + bundle.PLUGIN, "cv2/opencv_videoio_ffmpeg511_64.dll",
            "cv2/LICENSE-3RD-PARTY.txt")]
        other.append((bundle.PLUGIN, "target", "SYMLINK"))
        with patch.object(bundle, "PLUGIN_SHA256", self.digest):
            for key in (bundle.PLUGIN, bundle.PLUGIN.upper().replace("/", "\\")):
                for kind in ("BINARY", "DATA"):
                    self.assertEqual(bundle.png_entries([(key, str(self.plugin), kind)] + other), other)

    @patch("sys.platform", "win32")
    def test_same_name_different_bytes_stay(self):
        rows = [(bundle.PLUGIN, str(self.plugin), "BINARY")]
        with self.assertWarnsRegex(UserWarning, "Keeping unreviewed"):
            self.assertEqual(bundle.png_entries(rows), rows)

    @patch("sys.platform", "linux")
    def test_other_platforms_do_not_open_sources(self):
        rows = [(bundle.PLUGIN, "does-not-exist", "BINARY")]
        self.assertIs(bundle.png_entries(rows), rows)

    def test_real_tree_comparison_rejects_extra_missing_and_modified_files(self):
        before, after = self.root / "before", self.root / "after"
        notice = "_internal/cv2/LICENSE.txt"
        for directory in (before, after):
            (directory / "_internal/cv2").mkdir(parents=True)
            for key in (builds.LAUNCHER, "_internal/cv2/cv2.pyd", notice):
                (directory / key).write_bytes(b"fixture")
            with ZipFile(directory / builds.STDLIB, "w") as z:
                z.writestr("os.pyc", b"fixture")
        (before / builds.DLL).write_bytes(b"fixture")
        with patch.object(builds, "PLUGIN_SHA256", self.digest):
            self.assertEqual(builds.compare(before, after)["saved_bytes"], 7)
            (after / notice).write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "dependency"):
                builds.compare(before, after)
            (after / notice).rename(after / "unexpected.txt")
            with self.assertRaisesRegex(ValueError, "delta"):
                builds.compare(before, after)
            (after / "unexpected.txt").rename(after / notice)
            (after / notice).write_bytes(b"fixture")
            with ZipFile(after / builds.STDLIB, "a") as z:
                z.writestr("extra.pyc", b"unexpected")
            with self.assertRaisesRegex(ValueError, "base library"):
                builds.compare(before, after)


if __name__ == "__main__":
    unittest.main()
