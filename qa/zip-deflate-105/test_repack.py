"""Synthetic ZIP controls. Never launch any program from the test archives."""
from io import BytesIO
import unittest
from zipfile import ZIP_BZIP2, ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

from repack import compare_files


def sample(method=ZIP_DEFLATED, data=b"test", second="Windows/b", attributes=0x20, year=2020):
    buf = BytesIO()
    with ZipFile(buf, "w") as out:
        for name in ("Windows/a", second):
            item = ZipInfo(name, (year, 1, 1, 0, 0, 0))
            item.external_attr = attributes
            out.writestr(item, data, compress_type=method)
    return buf


class ZipControls(unittest.TestCase):
    def compare(self, buf):
        with ZipFile(sample()) as base, ZipFile(buf) as candidate:
            return compare_files(base, candidate)

    def test_store_and_deflate_preserve_content(self):
        self.assertEqual(self.compare(sample(ZIP_STORED))["methods"], {"store": 2, "deflate": 0})
        self.assertEqual(self.compare(sample())["methods"]["deflate"], 2)

    def test_equal_size_changed_bytes(self):
        with self.assertRaisesRegex(ValueError, "Content changed"):
            self.compare(sample(data=b"Test"))

    def test_incompatible_compression(self):
        with self.assertRaisesRegex(ValueError, "Unsupported ZIP"):
            self.compare(sample(method=ZIP_BZIP2))

    def test_replaced_and_duplicated_entries(self):
        with self.assertRaisesRegex(ValueError, "File list"):
            self.compare(sample(second="Windows/c"))
        with self.assertWarnsRegex(UserWarning, "Duplicate name"):
            buf = sample(second="Windows/a")
        with self.assertRaisesRegex(ValueError, "File list"):
            self.compare(buf)

    def test_windows_flags_and_time(self):
        for case in (dict(year=2021), dict(attributes=1), dict(attributes=2), dict(attributes=4)):
            with self.subTest(case=case), self.assertRaisesRegex(ValueError, "Metadata changed"):
                self.compare(sample(**case))


if __name__ == "__main__":
    unittest.main(verbosity=2)
