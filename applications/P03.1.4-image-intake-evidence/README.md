# P03.1.4 / Issue #30 — Desktop Read image intake

Owner-authorized change on isolated branch `codex/p030-read-image-intake`, based on Windows-validated UI head `2bd187ef2e0b01ce384b5c49b8ee56aefba8a7b3` (PR #41).

- A single dropped PNG, JPG/JPEG or BMP opens Read and uses the existing verified decoder. The drop handler ignores active app dialogs and asks the user to select one image if needed.
- Read accepts the desktop paste shortcut and offers a Paste screenshot button. It uses the clipboard image only when requested, checks pixel and PNG byte limits, and removes its temporary PNG after the shared decode path returns.
- File picker, drop and paste reuse the same exact-byte state. An invalid attempted decode clears the prior result and disables save. An empty clipboard or a rejected multi-file selection leaves the current result intact.
- The focused font color keeps the new secondary action readable with keyboard navigation.

## Executed evidence

Windows 10 Pro x64 build 19045, Godot `4.6.3.stable.official.7d41c59c4`.

| Verification | Result |
| --- | --- |
| Godot source import | Exit 0. [Log](import.txt) |
| Two-style image-intake regression with the existing Python codec | 12/12 assertions, exit 0. Drives the connected `Window.files_dropped` signal and the clipboard-image handler with synthetic pixels, including failed input and exact BOM/CRLF recovery. [Log](intake.txt) |
| Existing focus, decode state, UTF-8 import suites | 18 + 18 + 16 assertions passed, all exit 0. [Focus](test_focus_traversal.txt) · [Decode](test_decode_state.txt) · [Import](test_utf8_import.txt) |
| Official Windows release export and headless startup | Both exit 0, no script errors. [Export](export.txt) · [Startup](export-startup.txt) · [EXE/PCK/codec SHA-256](export-sha256.txt) |
| Actual Windows clipboard input | At 125% with `--resolution 960x640`, fed synthetic card pixels through the Windows clipboard (original clipboard restored). Ctrl+V in Professional and Paste screenshot in Simple used the bundled codec and displayed the expected 31-byte verified payload, SHA-256 `2ba8674f71d9a36821004e64a9ad08fa04364f381615842fd4d983a6a79a4f19`. [Professional](windows-professional-paste.jpg) · [Simple](windows-simple-paste.jpg) |

Commands: `godot --headless --path godot/VDCodePrompt --editor --import --quit`; `godot --headless --path godot/VDCodePrompt --script res://tests/<suite>.gd` using the existing Python environment; `packaging/export-godot-windows.ps1` using the installed 4.6.3 templates and existing standalone codec; then `VDCodePrompt.console.exe --headless --quit-after 3` and `VDCodePrompt.exe --resolution 960x640`.

The first export attempt ran out of space while copying the codec. A new output folder on D: resolved it. The failed copy was removed. Physical Explorer-to-window drag, manual regional snipping, other DPI settings and non-Windows builds were not exercised in this change. The existing decoder's image geometry constraints still apply. [Evidence SHA-256 manifest](SHA256SUMS).
