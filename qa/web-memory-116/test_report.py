"""Refusal tests against a copy of the first complete recorded sample."""
import json
from pathlib import Path
import unittest

from measure import kind
from report import validate


class Review(unittest.TestCase):
    def setUp(self):
        self.run_data = json.loads((Path(__file__).parent / "evidence/batch-2/desktop-1.json").read_bytes())
        validate(self.run_data)

    def test_partial_run(self):
        self.run_data["status"] = "failed"
        with self.assertRaises(ValueError):
            validate(self.run_data)

    def test_skipped_or_duplicate(self):
        s = self.run_data["samples"][1]
        s["skipped"].append({"pid": 1})
        with self.assertRaises(ValueError):
            validate(self.run_data)
        s["skipped"].clear()
        s["processes"].append(s["processes"][0])
        with self.assertRaises(ValueError):
            validate(self.run_data)

    def test_missing_wasm(self):
        self.run_data["samples"][-1]["document_wasm_bytes"] = []
        with self.assertRaises(ValueError):
            validate(self.run_data)

    def test_wrong_fixture(self):
        self.run_data["checks"]["offline_max"]["length"] = 1
        with self.assertRaises(ValueError):
            validate(self.run_data)

    def test_process_labels(self):
        for flag, role in [([], "browser"), (["--type=renderer"], "renderer"),
                           (["--type=gpu-process"], "gpu-process"), (["--type=extra"], "other-chrome")]:
            self.assertEqual(kind("chrome.exe", flag), role)
        self.assertEqual(kind("node.exe", []), "driver")


if __name__ == "__main__":
    unittest.main()
