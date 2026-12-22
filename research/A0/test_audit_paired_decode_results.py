import copy
import json
import tempfile
import unittest
from pathlib import Path

from audit_paired_decode_results import audit_rows, load_jsonl
from test_real_capture_schemas import load_schema, valid_decode_result

SCHEMA_PATH = Path(__file__).with_name("real-capture-decode-results.schema.json")


def row(pipeline, *, status="VERIFIED", output=None, exact=True, latency=10.0):
    result = valid_decode_result()
    result.update({
        "pipeline": pipeline,
        "status": status,
        "output_payload_sha256": output if output is not None else result["expected_payload_sha256"],
        "exact_match": exact,
        "latency_ms": latency,
        "preflight_calls": 0 if pipeline == "baseline" else 1,
    })
    if status != "VERIFIED" and output is None:
        result["output_payload_sha256"] = None
        result["exact_match"] = False
    return result


class PairedDecodeAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = load_schema(SCHEMA_PATH)

    def audit(self, records):
        return audit_rows([(i + 1, r) for i, r in enumerate(records)], self.schema)

    def test_valid_pair_exact_hash_and_latency_ratio(self):
        result = self.audit([row("baseline", latency=10), row("preflight", latency=8)])
        self.assertTrue(result["ok"], result["errors"])
        self.assertEqual(result["complete_pairs"], 1)
        self.assertEqual(result["pairs"][0]["latency_ratio_preflight_over_baseline"], 0.8)

    def test_verified_with_wrong_output_hash_is_rejected(self):
        result = self.audit([row("baseline", output="f" * 64), row("preflight")])
        self.assertFalse(result["ok"])
        self.assertTrue(any("not exact recovery" in e for e in result["errors"]))

    def test_exact_match_claim_cannot_disagree_with_hashes(self):
        result = self.audit([row("baseline", output="f" * 64), row("preflight")])
        self.assertTrue(any("disagrees with independently computed" in e for e in result["errors"]))

    def test_missing_partner_is_rejected(self):
        result = self.audit([row("baseline")])
        self.assertFalse(result["ok"])
        self.assertTrue(any("missing partner" in e for e in result["errors"]))

    def test_duplicate_pipeline_row_is_rejected(self):
        result = self.audit([row("baseline"), row("baseline"), row("preflight")])
        self.assertFalse(result["ok"])
        self.assertTrue(any("duplicate baseline" in e for e in result["errors"]))

    def test_expected_hash_mismatch_between_pair_is_rejected(self):
        pre = row("preflight")
        pre["expected_payload_sha256"] = "e" * 64
        result = self.audit([row("baseline"), pre])
        self.assertFalse(result["ok"])
        self.assertTrue(any("expected_payload_sha256" in e for e in result["errors"]))

    def test_environment_mismatch_is_rejected(self):
        pre = row("preflight")
        pre["environment_id"] = "different-host"
        result = self.audit([row("baseline"), pre])
        self.assertFalse(result["ok"])
        self.assertTrue(any("environment_id" in e for e in result["errors"]))

    def test_execution_order_mismatch_is_rejected(self):
        pre = row("preflight")
        pre["execution_order"] = "preflight_first"
        result = self.audit([row("baseline"), pre])
        self.assertFalse(result["ok"])
        self.assertTrue(any("execution_order" in e for e in result["errors"]))

    def test_status_discordance_is_preserved_and_latency_ratio_suppressed(self):
        pre = row("preflight", status="NOT_FOUND", output=None, exact=False, latency=8)
        result = self.audit([row("baseline", latency=10), pre])
        self.assertFalse(result["ok"])
        self.assertEqual(result["discordant_pairs"], 1)
        self.assertTrue(result["pairs"][0]["discordant"])
        self.assertIsNone(result["pairs"][0]["latency_ratio_preflight_over_baseline"])

    def test_failed_status_with_matching_hash_is_not_exact_success(self):
        base = row("baseline", status="NOT_FOUND", output="a" * 64, exact=False)
        pre = row("preflight", status="NOT_FOUND", output="a" * 64, exact=False)
        result = self.audit([base, pre])
        self.assertTrue(result["ok"], result["errors"])
        self.assertFalse(result["pairs"][0]["baseline_exact_match"])

    def test_repetition_is_part_of_pair_key(self):
        b1, p1 = row("baseline"), row("preflight")
        b2, p2 = row("baseline"), row("preflight")
        b2["repetition"] = p2["repetition"] = 2
        result = self.audit([b1, p1, b2, p2])
        self.assertTrue(result["ok"], result["errors"])
        self.assertEqual(result["complete_pairs"], 2)

    def test_decoder_commit_mismatch_is_rejected(self):
        pre = row("preflight")
        pre["decoder_commit"] = "f" * 40
        result = self.audit([row("baseline"), pre])
        self.assertFalse(result["ok"])
        self.assertTrue(any("decoder_commit" in e for e in result["errors"]))

    def test_schema_invalid_unhashable_pair_key_does_not_crash(self):
        bad = row("baseline")
        bad["capture_id"] = ["not", "hashable"]
        result = self.audit([bad, row("preflight")])
        self.assertFalse(result["ok"])
        self.assertTrue(any("schema:" in e for e in result["errors"]))

    def test_nonfinite_or_unrepresentable_latency_is_rejected(self):
        for latency in (float("nan"), float("inf"), 10**400):
            with self.subTest(latency=latency):
                result = self.audit([row("baseline", latency=latency), row("preflight")])
                self.assertFalse(result["ok"])
                self.assertTrue(result["errors"])

    def test_overflowing_latency_ratio_is_rejected(self):
        result = self.audit([row("baseline", latency=1e-308), row("preflight", latency=1e308)])
        self.assertFalse(result["ok"])
        self.assertIsNone(result["pairs"][0]["latency_ratio_preflight_over_baseline"])

    def test_malformed_jsonl_reports_line_number(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.jsonl"
            path.write_text('{"valid": true}\n{"broken":\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "line 2"):
                load_jsonl(path)


if __name__ == "__main__":
    unittest.main(verbosity=2)
