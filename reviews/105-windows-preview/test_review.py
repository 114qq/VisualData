"""Small negative controls for the read-only package review helpers."""
from io import BytesIO
import unittest
from zipfile import ZipFile

from compare import SCRIPTS, check_metadata, entries
from delivery import pck


class ReviewTests(unittest.TestCase):
    def records(self):
        return [[s, "sha256=" + "A" * 43, "108355"] for s in sorted(SCRIPTS)] + [
            ["numpy/version.py", "sha256=" + "B" * 43, "100"]
        ]

    def updated(self):
        rows = self.records()
        for row in rows[:2]:
            row[1] = "sha256=" + "C" * 43
        return rows

    def test_only_two_install_script_hashes(self):
        self.assertEqual(set(check_metadata(self.records(), self.updated())), SCRIPTS)
        for index, field, value in [(2, 1, "sha256=" + "C" * 43), (1, 2, "12"),
                                    (0, 0, "renamed"), (0, 1, "md5=bad")]:
            with self.subTest(index=index, field=field):
                after = self.updated()
                after[index][field] = value
                with self.assertRaises(ValueError):
                    check_metadata(self.records(), after)

    def test_no_unexpected_records(self):
        with self.assertRaises(ValueError):
            check_metadata(self.records(), self.updated()[:-1])
        with self.assertRaises(ValueError):
            check_metadata(self.records(), self.updated()[::-1])
        with self.assertRaises(ValueError):
            check_metadata(self.records(), self.records())

    def test_duplicate_windows_file_names(self):
        with ZipFile(BytesIO(), "w") as archive:
            archive.writestr("a/Path", b"a")
            archive.writestr("A/path", b"b")
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                entries(archive)

    def test_unknown_pack(self):
        with self.assertRaises(ValueError):
            pck(b"not a PCK")


if __name__ == "__main__":
    unittest.main()
