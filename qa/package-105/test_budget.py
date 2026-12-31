import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from budget import baseline, compare, measure


class BudgetChecks(unittest.TestCase):
    def setUp(self):
        self.ref = (250, {"Windows/app.exe": (800, 150)})

    def test_measured_split(self):
        self.assertEqual(baseline("windows")[0], 101773678)
        self.assertEqual(baseline("web")[0], 9981164)
        self.assertFalse(compare(self.ref, self.ref)["review"])

    def test_compressed_totals_include_zip_overhead(self):
        self.assertTrue(compare(self.ref, (251, self.ref[1]))["review"])

    def test_raw_growth_despite_smaller_download(self):
        r = compare(self.ref, (200, {"Windows/app.exe": (900, 100)}))
        self.assertTrue(r["review"])
        self.assertEqual(r["largest_raw_increases"][0]["raw_delta"], 100)
        self.assertEqual(r["largest_compressed_increases"], [])

    def test_missing_file_cannot_look_like_a_win(self):
        r = compare(self.ref, (100, {"Windows/unrelated.txt": (5, 4)}))
        self.assertTrue(r["review"])
        self.assertEqual(r["missing"], ["Windows/app.exe"])
        self.assertEqual(r["added"], ["Windows/unrelated.txt"])

    def test_offsetting_increases_reported(self):
        old = (420, {"a": (100, 90), "b": (85, 65)})
        new = (410, {"a": (80, 65), "b": (80, 80)})
        result = compare(old, new)
        self.assertFalse(result["review"])
        self.assertEqual(result["largest_compressed_increases"][0]["path"], "b")

    def test_wrong_or_ambiguous_packages(self):
        cases = [[], ["Windows/a", "Web/b"], ["Windows/a", "Windows/A"],
                 ["Windows/../x"], ["Windows//x"], ["Windows/C:foo"]]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.zip"
            for names in cases:
                with self.subTest(names=names):
                    with ZipFile(path, "w") as archive:
                        for name in names:
                            archive.writestr(name, b"x")
                    with self.assertRaises(ValueError):
                        measure(path, "windows")


if __name__ == "__main__":
    unittest.main(verbosity=2)
