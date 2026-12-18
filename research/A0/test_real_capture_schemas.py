#!/usr/bin/env python3
"""Executable Draft 2020-12 schema contract tests for P02.6.6.

Install the pinned test dependency with:
    python -m pip install -r requirements-research-validation.txt
Run from the repository root with:
    python -m unittest -v research.A0.test_real_capture_schemas
"""
from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent
MANIFEST_SCHEMA_PATH = ROOT / "real-capture-manifest.schema.json"
RESULT_SCHEMA_PATH = ROOT / "real-capture-decode-results.schema.json"


def load_schema(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def valid_capture():
    return {
        "schema_version": "1.0",
        "study_id": "P02.6.6",
        "capture_id": "cap-001",
        "trial_id": "trial-001",
        "independent_unit_id": "unit-001",
        "split": "pilot",
        "captured_at_utc": "2026-12-18T10:00:00Z",
        "order_index": 0,
        "target": {
            "target_id": "target-001",
            "payload_sha256": "a" * 64,
            "payload_bytes": 32,
            "encoder_commit": "b" * 40,
            "grid": 64,
            "method": 1,
            "profile": 3,
            "cell_pitch_mm": 1.0,
            "symbol_width_mm": 72.0,
            "symbol_height_mm": 72.0,
        },
        "print": {
            "print_instance_id": "print-001",
            "printer_make_model": "Test printer",
            "technology": "laser",
            "resolution_dpi_x": 600,
            "resolution_dpi_y": 600,
            "media_description": "plain paper",
            "scale_mode": "actual_size",
            "measured_symbol_width_mm": 72.0,
            "measured_symbol_height_mm": 72.0,
        },
        "capture": {
            "device_make": "TestCo",
            "device_model": "Phone 1",
            "camera_module": "rear-main",
            "capture_app": "Camera",
            "capture_app_version": "1.0",
            "capture_session_id": "session-001",
            "distance_mm": 300.0,
            "yaw_deg": 0.0,
            "pitch_deg": 0.0,
            "roll_deg": 0.0,
            "illumination_lux": 400.0,
            "lux_meter_model": "Meter 1",
            "focus_mode": "auto",
            "flash_mode": "off",
        },
        "image": {
            "path": "images/capture-001.jpg",
            "sha256": "c" * 64,
            "bytes": 1000,
            "mime_type": "image/jpeg",
            "width_px": 1920,
            "height_px": 1080,
            "is_original": True,
        },
        "processing": {"applied": False, "operations": []},
    }


def valid_decode_result():
    return {
        "schema_version": "1.0",
        "study_id": "P02.6.6",
        "capture_id": "cap-001",
        "pipeline": "baseline",
        "decoder_commit": "d" * 40,
        "run_id": "run-001",
        "repetition": 1,
        "execution_order": "baseline_first",
        "expected_payload_sha256": "a" * 64,
        "status": "VERIFIED",
        "output_payload_sha256": "a" * 64,
        "exact_match": True,
        "latency_ms": 10.5,
        "full_warps": 840,
        "candidate_count": 10,
        "preflight_calls": 0,
        "failure_stage": None,
        "environment_id": "python-linux-test",
    }


class ManifestSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = load_schema(MANIFEST_SCHEMA_PATH)
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(
            cls.schema, format_checker=FormatChecker()
        )

    def assert_invalid(self, instance):
        errors = list(self.validator.iter_errors(instance))
        self.assertTrue(errors, "Expected schema validation to fail")

    def test_valid_capture_record(self):
        self.assertEqual(list(self.validator.iter_errors(valid_capture())), [])

    def test_utc_timestamp_requires_z_suffix(self):
        row = valid_capture()
        row["captured_at_utc"] = "2026-12-18T18:00:00+08:00"
        self.assert_invalid(row)

    def test_dotdot_terminal_path_segment_is_rejected(self):
        row = valid_capture()
        row["image"]["path"] = "images/capture-001/.."
        self.assert_invalid(row)

    def test_dot_terminal_path_segment_is_rejected(self):
        row = valid_capture()
        row["image"]["path"] = "images/."
        self.assert_invalid(row)

    def test_absolute_path_is_rejected(self):
        row = valid_capture()
        row["image"]["path"] = "/tmp/capture.jpg"
        self.assert_invalid(row)

    def test_unknown_top_level_field_is_rejected(self):
        row = valid_capture()
        row["unreviewed_metadata"] = "not allowed"
        self.assert_invalid(row)

    def test_original_cannot_reference_another_capture(self):
        row = valid_capture()
        row["image"]["source_capture_id"] = "cap-source"
        self.assert_invalid(row)

    def test_derivative_requires_source_capture(self):
        row = valid_capture()
        row["image"]["is_original"] = False
        self.assert_invalid(row)

    def test_original_cannot_claim_processing(self):
        row = valid_capture()
        row["processing"] = {"applied": True, "operations": ["crop"]}
        self.assert_invalid(row)

    def test_non_utc_or_invalid_timestamp_rejected(self):
        row = valid_capture()
        row["captured_at_utc"] = "2026-13-99T99:99:99Z"
        self.assert_invalid(row)

class DecodeResultSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = load_schema(RESULT_SCHEMA_PATH)
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(
            cls.schema, format_checker=FormatChecker()
        )

    def test_valid_baseline_result(self):
        self.assertEqual(list(self.validator.iter_errors(valid_decode_result())), [])

    def test_baseline_must_not_call_preflight(self):
        row = valid_decode_result()
        row["preflight_calls"] = 1
        self.assertTrue(list(self.validator.iter_errors(row)))

    def test_nonverified_cannot_claim_exact_match(self):
        row = valid_decode_result()
        row["status"] = "NOT_FOUND"
        self.assertTrue(list(self.validator.iter_errors(row)))

    def test_exact_match_requires_verified_status(self):
        row = valid_decode_result()
        row["status"] = "NOT_FOUND"
        row["exact_match"] = True
        self.assertTrue(list(self.validator.iter_errors(row)))

    def test_preflight_must_be_explicit_pipeline(self):
        row = valid_decode_result()
        row["pipeline"] = "experimental"
        self.assertTrue(list(self.validator.iter_errors(row)))

    def test_hash_mismatch_is_a_cross_field_invariant_not_schema_feature(self):
        # JSON Schema cannot compare two arbitrary instance property values.
        # This record is structurally valid; the result-analysis validator must
        # compare output_payload_sha256 with expected_payload_sha256.
        row = valid_decode_result()
        row["output_payload_sha256"] = "e" * 64
        self.assertEqual(list(self.validator.iter_errors(row)), [])
        self.assertNotEqual(
            row["output_payload_sha256"], row["expected_payload_sha256"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
