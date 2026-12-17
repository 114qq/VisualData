import hashlib
import json
import struct
import tempfile
import subprocess
import sys
import unittest
import zlib
from pathlib import Path

from validate_real_capture_manifest import validate_records


def png_1x1() -> bytes:
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" +
            chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress(b"\x00\xff\x00\x00")) +
            chunk(b"IEND", b""))


class CaptureManifestTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "images").mkdir()
        self.image_bytes = png_1x1()
        (self.root / "images" / "capture-001.png").write_bytes(self.image_bytes)
        self.record = {
            "schema_version": "1.0", "study_id": "P02.6.6",
            "capture_id": "cap-001", "trial_id": "trial-001",
            "independent_unit_id": "unit-001", "split": "pilot",
            "captured_at_utc": "2026-12-17T12:00:00Z", "order_index": 0,
            "target": {"target_id": "target-g64-p3", "payload_sha256": "b" * 64,
                       "payload_bytes": 32, "encoder_commit": "a" * 40,
                       "grid": 64, "method": 1, "profile": 3,
                       "cell_pitch_mm": 1.0, "symbol_width_mm": 72.0,
                       "symbol_height_mm": 72.0},
            "print": {"print_instance_id": "print-001", "printer_make_model": "Printer X",
                      "technology": "laser", "resolution_dpi_x": 600,
                      "resolution_dpi_y": 600, "media_description": "plain paper 90 gsm",
                      "scale_mode": "actual_size", "measured_symbol_width_mm": 72.1,
                      "measured_symbol_height_mm": 72.0},
            "capture": {"device_make": "DeviceCo", "device_model": "Phone X",
                        "camera_module": "rear-main", "capture_app": "Camera",
                        "capture_app_version": "1.0", "capture_session_id": "session-001",
                        "distance_mm": 300.0, "yaw_deg": 0.0, "pitch_deg": 0.0,
                        "roll_deg": 0.0, "illumination_lux": 400.0,
                        "lux_meter_model": "Meter X", "focus_mode": "auto",
                        "flash_mode": "off", "exposure_time_s": 0.01, "iso": 100},
            "image": {"path": "images/capture-001.png",
                      "sha256": hashlib.sha256(self.image_bytes).hexdigest(),
                      "bytes": len(self.image_bytes), "mime_type": "image/png",
                      "width_px": 1, "height_px": 1, "is_original": True},
            "processing": {"applied": False, "operations": []},
        }

    def tearDown(self):
        self.temp.cleanup()

    def validate(self, record=None, verify=True):
        return validate_records([(1, record or self.record)], self.root,
                                verify_images=verify)

    def test_valid_original_verifies_file_hash_and_dimensions(self):
        result = self.validate()
        self.assertTrue(result["ok"], result["errors"])
        self.assertEqual(result["files_verified"], 1)
        self.assertEqual(result["dimension_checks"], 1)

    def test_metadata_only_is_explicit_and_warns(self):
        result = self.validate(verify=False)
        self.assertTrue(result["ok"], result["errors"])
        self.assertEqual(result["files_verified"], 0)
        self.assertTrue(any("metadata-only" in x for x in result["warnings"]))

    def test_hash_mismatch_is_rejected(self):
        record = json.loads(json.dumps(self.record))
        record["image"]["sha256"] = "c" * 64
        result = self.validate(record)
        self.assertFalse(result["ok"])
        self.assertTrue(any("sha256 does not match" in x for x in result["errors"]))

    def test_dimension_mismatch_is_rejected(self):
        record = json.loads(json.dumps(self.record))
        record["image"]["width_px"] = 2
        result = self.validate(record)
        self.assertFalse(result["ok"])
        self.assertTrue(any("recorded dimensions" in x for x in result["errors"]))

    def test_path_traversal_is_rejected(self):
        record = json.loads(json.dumps(self.record))
        record["image"]["path"] = "../capture-001.png"
        result = self.validate(record, verify=False)
        self.assertFalse(result["ok"])
        self.assertTrue(any("path components are forbidden" in x for x in result["errors"]))

    def test_duplicate_capture_id_is_rejected(self):
        record = json.loads(json.dumps(self.record))
        record["trial_id"] = "trial-002"
        record["capture"]["capture_session_id"] = "session-002"
        result = validate_records([(1, self.record), (2, record)], self.root, verify_images=False)
        self.assertFalse(result["ok"])
        self.assertTrue(any("duplicate capture_id" in x for x in result["errors"]))

    def test_missing_image_is_rejected(self):
        record = json.loads(json.dumps(self.record))
        record["image"]["path"] = "images/missing.png"
        result = self.validate(record)
        self.assertFalse(result["ok"])
        self.assertTrue(any("file does not exist" in x for x in result["errors"]))

    def test_print_instance_cannot_cross_splits(self):
        record = json.loads(json.dumps(self.record))
        record["capture_id"] = "cap-002"
        record["trial_id"] = "trial-002"
        record["independent_unit_id"] = "unit-002"
        record["split"] = "holdout"
        record["capture"]["capture_session_id"] = "session-002"
        record["image"]["path"] = "images/capture-002.png"
        result = validate_records([(1, self.record), (2, record)], self.root, verify_images=False)
        self.assertFalse(result["ok"])
        self.assertTrue(any("leaks across splits" in x for x in result["errors"]))

    def test_symlink_escape_is_rejected(self):
        outside = self.root.parent / (self.root.name + "-outside.png")
        outside.write_bytes(self.image_bytes)
        link = self.root / "images" / "escape.png"
        try:
            link.symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks unavailable in this environment")
        record = json.loads(json.dumps(self.record))
        record["image"]["path"] = "images/escape.png"
        record["image"]["sha256"] = hashlib.sha256(self.image_bytes).hexdigest()
        record["image"]["bytes"] = len(self.image_bytes)
        result = self.validate(record)
        self.assertFalse(result["ok"])
        self.assertTrue(any("escapes the capture root" in x for x in result["errors"]))
        outside.unlink(missing_ok=True)

    def test_metadata_only_still_rejects_unsafe_path(self):
        record = json.loads(json.dumps(self.record))
        record["image"]["path"] = "../outside.png"
        result = self.validate(record, verify=False)
        self.assertFalse(result["ok"])
        self.assertTrue(any("path components" in x for x in result["errors"]))

    def test_malformed_types_do_not_crash_validator(self):
        record = json.loads(json.dumps(self.record))
        record["split"] = []
        record["target"]["grid"] = []
        record["print"]["technology"] = []
        record["capture"]["stabilization"] = []
        result = self.validate(record, verify=False)
        self.assertFalse(result["ok"])

    def test_derived_image_must_link_to_original(self):
        original = json.loads(json.dumps(self.record))
        derived = json.loads(json.dumps(self.record))
        derived["capture_id"] = "cap-002"
        derived["image"]["path"] = "images/derived.png"
        derived["image"]["is_original"] = False
        derived["image"]["source_capture_id"] = "cap-001"
        derived["processing"] = {"applied": True, "operations": ["lossless crop"]}
        derived["image"]["sha256"] = "c" * 64
        derived["image"]["bytes"] = len(self.image_bytes)
        result = validate_records([(1, original), (2, derived)], self.root, verify_images=False)
        self.assertTrue(result["ok"], result["errors"])
        self.assertEqual(result["derived_images"], 1)

    def test_cli_accepts_valid_manifest_and_verifies_file(self):
        manifest = self.root / "valid-manifest.jsonl"
        manifest.write_text(json.dumps(self.record) + "\n", encoding="utf-8")
        script = Path(__file__).with_name("validate_real_capture_manifest.py")
        proc = subprocess.run([sys.executable, str(script), str(manifest)],
                              capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn('"files_verified": 1', proc.stdout)

    def test_cli_returns_nonzero_for_invalid_manifest(self):
        manifest = self.root / "manifest.jsonl"
        bad = json.loads(json.dumps(self.record))
        bad["image"]["sha256"] = "c" * 64
        manifest.write_text(json.dumps(bad) + "\n", encoding="utf-8")
        script = Path(__file__).with_name("validate_real_capture_manifest.py")
        proc = subprocess.run([sys.executable, str(script), str(manifest)],
                              capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("sha256 does not match", proc.stdout)

    def test_target_size_must_match_grid_and_pitch(self):
        record = json.loads(json.dumps(self.record))
        record["target"]["symbol_width_mm"] = 70.0
        result = self.validate(record, verify=False)
        self.assertFalse(result["ok"])
        self.assertTrue(any("must equal (grid + 8)" in x for x in result["errors"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
