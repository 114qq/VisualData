"""Regression fixtures for the offline guide. These values never enter a package."""
from copy import deepcopy
import unittest

from build import validate_manifest


def fixture():
    sha = "a" * 40
    base = dict(source=sha, run=1, sha256="2" * 64, bytes=1234,
                created="2026-01-01T00:00:00Z", expires="2026-01-02T00:00:00Z")
    return {"windows": dict(base, name="VisualData-P0-Windows-" + sha, id=1),
            "web": dict(base, name="VisualData-Web-" + sha, id=2)}


class ManifestTests(unittest.TestCase):
    def test_complete_or_pending(self):
        validate_manifest(fixture())
        validate_manifest({"web": {}, "windows": {}})

    def test_refuse_mixed_stale_or_unsafe_fields(self):
        metadata = fixture()
        for key, value in (("id", 1), ("run", 4), ("source", "b" * 40), ("sha256", "x"),
                           ("name", "old"), ("bytes", 0), ("expires", "2025-12-23T00:00:00Z"),
                           ("created", '<script>'), ("id", '2" onclick="alert(1)')):
            with self.subTest(key=key), self.assertRaises(ValueError):
                bad = deepcopy(metadata)
                bad["web"][key] = value
                validate_manifest(bad)

    def test_refuse_partial_guide(self):
        with self.assertRaises(ValueError):
            validate_manifest({"windows": fixture()["windows"], "web": {}})


if __name__ == "__main__":
    unittest.main()
