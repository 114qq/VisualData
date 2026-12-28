import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import patch

from make_vdcode import make_card
from vdcode_prompt_app import VDCodePromptApp


class DesktopDecodeStateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.directory = Path(cls.temp.name)
        cls.payloads = {"first": b"old synthetic prompt", "second": b"new synthetic prompt", "empty": b"", "binary": b"\xff\x00"}
        for name, payload in cls.payloads.items():
            make_card(payload, cls.directory / f"{name}.png")
        (cls.directory / "invalid.png").write_bytes(b"not an image")

    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        self.app = VDCodePromptApp(self.root)
        for name in ("showerror", "showwarning"):
            patcher = patch(f"vdcode_prompt_app.messagebox.{name}")
            patcher.start()
            self.addCleanup(patcher.stop)

    def select(self, name):
        path = str(self.directory / f"{name}.png") if name else ""
        with patch("vdcode_prompt_app.filedialog.askopenfilename", return_value=path):
            self.app.decode()

    def test_failed_new_decode_invalidates_old_result(self):
        self.assertTrue(self.app.save_button.instate(["disabled"]))
        self.assertTrue(self.app.copy_button.instate(["disabled"]))
        self.select("first")
        self.assertEqual(self.app.preview.get("1.0", "end-1c"), "old synthetic prompt")
        self.select("invalid")
        self.assertEqual(self.app.preview.get("1.0", "end-1c"), "")
        self.assertIsNone(self.app.decoded_bytes)
        self.assertIn("Decode failed", self.app.decode_status.get())
        self.assertTrue(self.app.copy_button.instate(["disabled"]))
        self.assertTrue(self.app.save_button.instate(["disabled"]))
        with patch.object(self.root, "clipboard_clear") as clear, patch("vdcode_prompt_app.filedialog.asksaveasfilename") as save_dialog:
            self.app.copy_text()
            self.app.save_exact()
            clear.assert_not_called()
            save_dialog.assert_not_called()

    def test_picker_cancel_preserves_result(self):
        self.select("first")
        self.select(None)
        self.assertEqual(self.app.decoded_bytes, self.payloads["first"])
        self.assertEqual(self.app.preview.get("1.0", "end-1c"), "old synthetic prompt")

    def test_success_after_failure_preserves_empty_and_binary(self):
        self.select("first")
        self.select("invalid")
        for name in ("empty", "binary", "second"):
            with self.subTest(name=name):
                self.select(name)
                self.assertEqual(self.app.decoded_bytes, self.payloads[name])
                self.assertFalse(self.app.save_button.instate(["disabled"]))
                self.assertEqual(self.app.copy_button.instate(["disabled"]), name == "binary")
                target = self.directory / f"saved-{name}.bin"
                with patch("vdcode_prompt_app.filedialog.asksaveasfilename", return_value=str(target)):
                    self.app.save_exact()
                self.assertEqual(target.read_bytes(), self.payloads[name])

    def test_save_dialog_cannot_export_newer_result(self):
        self.select("first")
        target = self.directory / "stale-save.bin"

        def choose_after_new_decode(**_kwargs):
            self.select("second")
            return str(target)

        with patch("vdcode_prompt_app.filedialog.asksaveasfilename", side_effect=choose_after_new_decode):
            self.app.save_exact()
        self.assertFalse(target.exists())
        self.assertEqual(self.app.decoded_bytes, self.payloads["second"])

    def test_save_dialog_cannot_export_failed_result(self):
        self.select("first")
        target = self.directory / "failed-save.bin"

        def choose_after_failed_decode(**_kwargs):
            self.select("invalid")
            return str(target)

        with patch("vdcode_prompt_app.filedialog.asksaveasfilename", side_effect=choose_after_failed_decode):
            self.app.save_exact()
        self.assertFalse(target.exists())
        self.assertIsNone(self.app.decoded_bytes)


if __name__ == "__main__":
    unittest.main(verbosity=2)
