import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

import verify_windows_archives as study


COMMIT = "a" * 40
CODEC, DESKTOP, COMBINED = study.PACKAGES


def fields(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.path = self.base / "BUILD-MANIFEST.json"
        variants = []
        self.archives = {}
        self.files = {}
        for name in (study.CODEC, study.DESKTOP):
            contents = {"运行/shared": b"same", "tool.exe": name.encode(), "empty": b""}
            files = [dict(path=key, **fields(value)) for key, value in contents.items()]
            variants.append(dict(name=name, unpacked_bytes=sum(map(len, contents.values())), files=files))
            self.files[name] = [(name + "/" + key, data) for key, data in contents.items()]
        self.manifest = dict(commit=COMMIT, variants=variants)
        for filename, folders in study.PACKAGES.items():
            self.pack(filename, [entry for folder in folders for entry in self.files[folder]])

    def pack(self, filename, entries):
        # Recompute the archive hash even in negative controls to exercise member validation.
        path = self.base / filename
        with ZipFile(path, "w") as archive:
            for name, data in entries:
                archive.writestr(name, data)
        self.archives[filename] = dict(path=filename, **fields(path.read_bytes()))

    def write_manifest(self):
        self.manifest["archives"] = list(self.archives.values())
        self.path.write_bytes(json.dumps(self.manifest).encode())

    def check(self):
        self.write_manifest()
        return study.report(self.path, COMMIT)

    def test_summary_counts_combined_files_once_per_tool(self):
        self.pack(CODEC, [(key.replace("/", "\\"), data) for key, data in self.files[study.CODEC]])
        report = self.check()
        for name, count, size in ((CODEC, 3, 16), (DESKTOP, 3, 23), (COMBINED, 6, 39)):
            self.assertIn(f"| {name} | {self.archives[name]['bytes']:,} | 0.00 | {size} | 0.00 | {count} |",
                          report)
        self.assertIn("2 identical files", report)
        self.assertIn("4 logical bytes per copy", report)

    def test_same_size_different_bytes(self):
        entries = self.files[study.CODEC]
        self.pack(CODEC, [(entries[0][0], b"else"), *entries[1:]])
        with self.assertRaisesRegex(ValueError, "content mismatch"):
            self.check()

    def test_combined_missing_desktop(self):
        self.pack(COMBINED, self.files[study.CODEC])
        with self.assertRaisesRegex(ValueError, "3 missing"):
            self.check()

    def test_extra_or_duplicate_path(self):
        entries = self.files[study.CODEC]
        self.pack(CODEC, [*entries, ("another/file", b"same")])
        with self.assertRaisesRegex(ValueError, "unexpected or repeated"):
            self.check()
        with self.assertWarnsRegex(UserWarning, "Duplicate name"):
            self.pack(CODEC, [*entries, entries[0]])
        with self.assertRaisesRegex(ValueError, "unexpected or repeated"):
            self.check()

    def test_hidden_file_in_inventory_only(self):
        self.manifest["variants"][0]["files"].append(dict(path="hidden.dat", **fields(b"")))
        with self.assertRaisesRegex(ValueError, "hidden.dat"):
            self.check()

    def test_ambiguous_windows_inventory(self):
        row = self.manifest["variants"][0]
        row["files"].append(dict(path="EMPTY", **fields(b"")))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.check()

    def test_wrong_unpacked_total(self):
        self.manifest["variants"][1]["unpacked_bytes"] += 1
        with self.assertRaisesRegex(ValueError, "unpacked size"):
            self.check()

    def test_unexpected_archive_name(self):
        self.archives[DESKTOP]["path"] = "../other.zip"
        with self.assertRaisesRegex(ValueError, "unexpected"):
            self.check()

    def test_source_mismatch(self):
        self.manifest["commit"] = "b" * 40
        with self.assertRaisesRegex(ValueError, "source commit"):
            self.check()

    def test_append_only_after_all_three_pass(self):
        summary = self.base / "summary.md"
        summary.write_bytes(b"earlier entry\n")
        command = [sys.executable, "-B", study.__file__, str(self.path), "--commit", COMMIT,
                   "--summary", str(summary)]
        self.write_manifest()
        good = subprocess.run(command, capture_output=True, text=True, timeout=15)
        self.assertEqual(good.returncode, 0, good.stderr)
        prior = summary.read_text(encoding="utf-8")
        self.assertEqual(prior, "earlier entry\n" + good.stdout)
        self.archives[COMBINED]["sha256"] = "0" * 64
        self.write_manifest()
        bad = subprocess.run(command, capture_output=True, text=True, timeout=15)
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("SHA-256 mismatch", bad.stderr)
        self.assertEqual(bad.stdout, "")
        self.assertEqual(summary.read_text(encoding="utf-8"), prior)


if __name__ == "__main__":
    unittest.main()
