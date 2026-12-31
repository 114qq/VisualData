"""Unit controls for exit-code and log handling, without launching a product."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from subprocess import CompletedProcess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import accept


class AcceptanceChecks(unittest.TestCase):
    def simulate(self, folder, startup, status=0):
        args = SimpleNamespace(source=folder, desktop=folder / "desktop", site=folder / "site",
                               guide_inputs=folder, output=folder / "out")

        def launch(command, *, stdout, **kwargs):
            if "--headless" in command:
                stdout.write(startup)
                return CompletedProcess(command, status)
            return CompletedProcess(command, 0)

        def tree(path):
            return {"tree_sha256": accept.WIN_TREE if path == args.desktop else accept.WEB_TREE}

        with patch.object(accept.subprocess, "check_output", side_effect=[accept.OWNER.encode(), b""]), \
                patch.object(accept.subprocess, "run", side_effect=launch), \
                patch.object(accept, "snapshot", side_effect=tree), \
                patch.object(accept, "digest", side_effect=lambda path: accept.GUIDE_INPUTS[path.name]), \
                redirect_stdout(StringIO()):
            accept.run(args)

    def test_accepts_clean_engine_start(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.simulate(Path(tmp), b"Godot Engine v4.6.3\nWARNING: a diagnostic\n")

    def test_rejects_failed_or_unconfirmed_start_and_retains_log(self):
        banner = b"Godot Engine v4.6.3\n"
        for status, data in [
            (0, banner + b'SCRIPT ERROR: Parse Error: Preload file "res://scripts/desktop_help.gd" does not exist.\n'),
            (0, banner + b"ERROR: Failed to load script\n"),
            (0, banner + b"FAIL: startup\n"),
            (0, b""),
            (0, b"unrelated launcher\n"),
            (1, banner),
        ]:
            with self.subTest(status=status, log=data), tempfile.TemporaryDirectory() as tmp:
                with self.assertRaisesRegex(ValueError, "start"):
                    self.simulate(Path(tmp), data, status)
                self.assertEqual((Path(tmp) / "out/start.log").read_bytes(), data)


if __name__ == "__main__":
    unittest.main(verbosity=2)
