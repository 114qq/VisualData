"""Synthetic negative controls. No preview ZIP or network needed."""

import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

import inventory


def synthetic(source=inventory.SOURCE, extra=False, corrupt=False):
    data = io.BytesIO()
    payload = json.dumps({"source": source}).encode()
    digest = hashlib.sha256(payload).hexdigest()
    with ZipFile(data, "w") as archive:
        archive.writestr("SOURCES.json", payload + (b" " if corrupt else b""))
        archive.writestr("SHA256SUMS", digest + "  SOURCES.json\n")
        if extra:
            archive.writestr("unexpected", b"")
    data.seek(0)
    return ZipFile(data)


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.verified = {f"sample-{i}": f"{i:064x}" for i in range(154)}
        self.rows = [
            dict(path=path, sha256_116=digest, status="BLOCKED", group="fixture")
            for path, digest in self.verified.items()
        ]
        self.rows.append(dict(path=inventory.ONLY_IN_106,
                              sha256_116="ABSENT", status="BLOCKED"))

    def test_wrong_archive(self):
        with tempfile.TemporaryDirectory() as folder:
            wrong = Path(folder) / "wrong.zip"
            wrong.write_bytes(b"invalid")
            with self.assertRaisesRegex(ValueError, "unexpected #116"):
                inventory.generate(wrong, wrong)

    def test_member_checks(self):
        with synthetic() as archive:
            self.assertEqual(set(inventory.verify_files(archive)), {"SOURCES.json"})

    def test_modified_member(self):
        with synthetic(corrupt=True) as archive, self.assertRaisesRegex(ValueError, "checksum"):
            inventory.verify_files(archive)

    def test_undeclared_file(self):
        with synthetic(extra=True) as archive, self.assertRaisesRegex(ValueError, "membership"):
            inventory.verify_files(archive)

    def test_other_source(self):
        with synthetic(source="other") as archive, self.assertRaisesRegex(ValueError, "source"):
            inventory.verify_files(archive)

    def test_absent_file_excluded(self):
        files = inventory.mapped(self.rows, self.verified)
        self.assertEqual(set(files), set(self.verified))

    def test_changed_status_even_if_absent(self):
        self.rows[-1]["status"] = "PASS"
        with self.assertRaisesRegex(ValueError, "status"):
            inventory.mapped(self.rows, self.verified)

    def test_mapped_digest_drift(self):
        self.rows[0]["sha256_116"] = self.rows[1]["sha256_116"]
        with self.assertRaisesRegex(ValueError, "mapping mismatch"):
            inventory.mapped(self.rows, self.verified)

    def test_removed_row(self):
        with self.assertRaisesRegex(ValueError, "coverage"):
            inventory.mapped(self.rows[1:], self.verified)

    def test_duplicate_path(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            inventory.mapped(self.rows + self.rows[:1], self.verified)

    def test_absent_file_reappears(self):
        self.verified[inventory.ONLY_IN_106] = "a" * 64
        with self.assertRaisesRegex(ValueError, "absence"):
            inventory.mapped(self.rows, self.verified)


if __name__ == "__main__":
    unittest.main(verbosity=2)
