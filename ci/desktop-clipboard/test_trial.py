"""Offline guard and reader regressions. Never writes to a clipboard."""
import json
import os
import subprocess
import unittest
from unittest.mock import patch

import trial


class ClipboardChecks(unittest.TestCase):
    def test_current_candidate_requires_matching_successful_audit(self):
        base = {"status": "passed", "source_commit": "candidate", "errors": []}
        with patch.dict(os.environ, {"VD_INTEROP_MANIFEST": "audit", "SOURCE_SHA": "candidate"}):
            for changes in [{}, {"source_commit": "old"}, {"status": "failed"}, {"errors": ["bad"]}]:
                value = {**base, **changes}
                with self.subTest(changes=changes), patch.object(
                        trial.Path, "read_bytes", return_value=json.dumps(value).encode()):
                    if changes:
                        with self.assertRaises(ValueError):
                            trial.current_candidate()
                    else:
                        self.assertEqual(trial.current_candidate(), base)

    def test_untrusted_desktop_refused_before_setup(self):
        for environment in [{}, {"GITHUB_ACTIONS": "true", "VD_HOSTED_ENV": "self-hosted"},
                            {"VD_HOSTED_ENV": "github-hosted"}]:
            with self.subTest(environment=environment), patch.dict(os.environ, environment, clear=True):
                with patch.object(trial, "prepare") as prepare, self.assertRaises(SystemExit):
                    trial.main()
                prepare.assert_not_called()

    def test_exact_external_bytes(self):
        wanted = b"a" * 64
        stale = b"b" * 64
        for win in (True, False):
            for code, data in [(0, wanted), (1, wanted), (0, stale), (0, b""),
                               (0, wanted + b"\r\n"), (0, wanted + b"\x00")]:
                reply = subprocess.CompletedProcess([], code, stdout=data)
                with self.subTest(windows=win, size=len(data), status=code), \
                        patch.object(trial, "WIN", win), patch.object(subprocess, "run", return_value=reply) as run:
                    if code == 0 and data == wanted:
                        trial.read_clipboard(wanted)
                    else:
                        with self.assertRaises(RuntimeError) as failure:
                            trial.read_clipboard(wanted)
                        self.assertNotIn(stale.decode(), str(failure.exception))
                    run.assert_called_once()
                    self.assertTrue(run.call_args.kwargs["capture_output"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
