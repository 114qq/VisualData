# Issue #30 — Decode error message follow-up

This narrow change follows the Windows baseline finding in Issue #31. The Godot UI maps the known invalid/oversized-image error to a short explanation and next step. Unknown codec output stays out of the dialog because it can contain local paths. The codec bridge protocol and the stale-result guard are preserved. The long-path overwrite layout is tracked separately under Issue #30.

## Executed on Windows

- Source base `716217004c7b9e71828326573db88598eb3b58c7` (PR #32 head), isolated worktree. Windows 10 Pro x64 build 19045, official Godot 4.6.3 `7d41c59c4`.
- Godot command `godot --headless --path godot/VDCodePrompt --script res://tests/test_decode_state.gd`, with `VDCODE_PYTHON` pointing to an isolated Python 3.10 environment using requirements-decoder.txt. Exit 0, 18 assertions passed. See [raw log](godot-decode-regression.txt). Real codec subprocesses were used. For the application-level save-refusal check the test emitted the picker selection against an existing disposable file and verified the refusal dialog and original bytes.
- Normal Windows export via `packaging/export-godot-windows.ps1`, with the official templates and existing bundled codec from #31, exit 0. EXE SHA-256 `91724f15024a3a545e28ccd83134403d31ce2323a38e51c95e4dfa282f732ab6`. The separate PCK contains the new UI and has SHA-256 `f2be5de16ee98f3d839139aae44c0c4384b0ba3d9deb75749967f7310e7a44ab`.
- Manually launched the new export with `--resolution 960x640` at 125%, opened Decode and selected a synthetic non-image with a PNG extension. The error displayed “This image is invalid or too large. Try the original VDCode PNG.” The preview stayed empty and exact save stayed disabled. See [production screenshot](invalid-image-production.jpg).
- Initial dependency probe using the system Python failed because OpenCV was missing. The isolated environment resolved the blocker. No full assistive-technology, minimum-window, or overwrite-dialog layout acceptance was run for this patch.
- Independent review requested from ChatGPT. The PR is stacked on PR #32 and intended for review before integration.

Python prompt byte preservation: ran `python test_m001_prompt.py` in the same environment, exit 0 ([raw log](python-prompt-regression.txt)).
