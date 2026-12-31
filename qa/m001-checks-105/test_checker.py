"""Run the standalone checker and deliberately incorrect copies, never edit the original."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SPEC = Path(__file__).resolve().parents[2] / "specification"
CHECK = SPEC / "check_m001_arithmetic.py"
EVIDENCE = SPEC / "evidence/M001-ARITHMETIC-CHECK-20261231.json"


def run_checker(script, optimized):
    flags = ["-O"] if optimized else []
    return subprocess.run([sys.executable, "-I", "-B", *flags, str(script)],
                          capture_output=True, text=True, timeout=20)


class ArithmeticTests(unittest.TestCase):
    def test_documented_result(self):
        expected = json.loads(EVIDENCE.read_bytes())
        expected["runtime"] = sys.version.split()[0]
        for mode in (False, True):
            with self.subTest(optimized=mode):
                run = run_checker(CHECK, mode)
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertEqual(json.loads(run.stdout), expected)

    def test_detects_incorrect_values(self):
        source = CHECK.read_text(encoding="utf-8")
        changes = [
            ("564400010040010100000000a97b", "564400010040010100000000a970", "header"),
            ("0x29B1", "0x29B0", "CRC"),
            ("223 * blocks - 32", "223 * blocks - 33", "capacity"),
            ("(multiplier * index) % encoded_bytes", "0 * index", "permutation"),
        ]
        with tempfile.TemporaryDirectory() as temp:
            script = Path(temp) / CHECK.name
            for old, new, label in changes:
                self.assertEqual(source.count(old), 1, label)
                script.write_bytes(source.replace(old, new).encode("utf-8"))
                for mode in (False, True):
                    with self.subTest(field=label, optimized=mode):
                        run = run_checker(script, mode)
                        self.assertNotIn("PASS", run.stdout,
                                         f"{label} accepted, exit {run.returncode}")
                        self.assertNotEqual(run.returncode, 0)
                        self.assertIn(label, run.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
