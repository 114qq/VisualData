# Issue #30 / PR #38 — Godot dual-UI runtime review

Reviewed exact PR head `cd11bdd53f7d9eb7d1cc2d5cc7727a4cacfce048` in a detached worktree. Verified ancestry includes PR #37 head `6fe084cc92a57efcf63bde0469b75de9aa928b29`. Windows 10 Pro x64 build 19045, display 1920×1080, official Godot binary reports `4.6.3.stable.official.7d41c59c4`. No product source or settings edits. Windows scaling was restored to its original 125%.

| Check | Result | Evidence |
| --- | --- | --- |
| Godot editor import and source startup | PASS | Both exit 0, no script errors. [Import](01-editor-import.txt), [startup](02-source-start.txt). |
| Unchanged Windows release preset export | PASS | Export script exits 0. [Export](03-export.txt). |
| Exported Windows app startup | FAIL | Exit 1. Cannot open `res://scenes/main_redesign.tscn`. The startup scene in `project.godot:5` is absent from the selected-scene list in `export_presets.cfg:9`, which still names only `main.tscn`. [Runtime error](04-export-start.txt). |
| Exported app workflow, DPI, screenshots, keyboard | NOT RUN | Exported app stops at startup. All UI captures in this report are from the exact source scene launched with the Godot debug runner. |
| Source Create empty, 2-byte accented input, 3313 within limit and 3314 blocked, both styles | PASS | Ordered assertions in [source workflow log](06-source-workflows.txt). |
| Source text, byte-count and untouched BOM/CRLF snapshot survive repeated switches, both styles | PASS | Four switches from each starting style after importing the same 31-byte fixture. |
| Source generated PNG, Read empty, valid decode, exact save, and recovered preview/status survive repeated switches, both styles | PASS | Uses existing packaged codec for real round trips. Each source and recovered file SHA-256 is `2ba8674f71d9a36821004e64a9ad08fa04364f381615842fd4d983a6a79a4f19`. Read success was also rendered and observed on both styles at 125%. |
| Source invalid image clears preview and disables save, both styles | PASS | Open flow after successful decode, existing codec rejects the synthetic invalid PNG, assertion verifies cleared state. |
| Source save refusal, both styles | PASS | Harness drives the application callback by emitting the existing picker signal against a disposable existing file. Refusal dialog and original bytes are asserted. Confirmation through the live overwrite prompt is NOT RUN. |
| Source Create and Read empty layouts at requested 960×640, 100% / 125% / 150%, both styles | PASS | All visible controls fit on each empty screen. Captures include chrome and are 962×672, 770×543, and 641×457 respectively. Populated and success screens were also captured at 125%. Other populated DPI combinations and long-path confirmation layout are NOT RUN. |
| Forward / reverse Tab out of Create text editor, both styles | FAIL | The focus border stays on the editor. In Simple, visible byte count increases 25→26→27. In Professional it increases 27→28→29. Plain Tab traversal cannot complete the workflow from this control. Screen readers and keys outside this check are NOT RUN. |

Also observed that both Read success screens show very pale recovered text against a gray field. Read remains functional but the preview is difficult to read. Formal contrast measurement is NOT RUN.

## Commands and artifact provenance

Run from the isolated checkout, with `GODOT` standing for the installed Godot 4.6.3 console binary.

- `GODOT --headless --path godot/VDCodePrompt --editor --import --quit` and `GODOT --headless --path godot/VDCodePrompt --quit-after 3`.
- `packaging/export-godot-windows.ps1 -GodotExe <GODOT> -CodecDirectory <previously built bundled codec folder> -OutputDirectory dist-review`.
- `dist-review/VDCodePrompt.console.exe --headless --quit-after 3`.
- For source workflow tests, copied the installed Godot binaries into the temporary output directory beside the existing bundled codec. From the project root, set `VD_DUAL_FIXTURES` to an empty disposable directory and run `dist-review/GodotReview_console.exe --headless --path godot/VDCodePrompt --script <absolute path to review-harness.gd>`. The harness is included as [plain text](review-harness.gd.txt). The first harness run kept test modals open between actions and generated exclusive-window diagnostics. The retained [first run](05-first-harness-run.txt) records those diagnostics. The final harness closes each checked modal and passed 26/26 assertions, exit 0, no engine errors.
- Source screenshots use `dist-review/GodotReview.exe --path <checkout>/godot/VDCodePrompt --resolution 960x640`, relaunched after each Windows scale change. No production screenshot was obtainable because that executable failed to start.

| Local artifact | SHA-256 |
| --- | --- |
| Windows release EXE | `91724f15024a3a545e28ccd83134403d31ce2323a38e51c95e4dfa282f732ab6` |
| Windows release PCK | `886b39a40c0ea0b100de320574403474412ce7c4f4f783648a8ead00a4da5a6f` |
| Windows release console wrapper | `8c0d228f34db4d6a191b9a2247ec8cb595ac33357ac20c985484f21dc845f69c` |
| Godot source visual runner | `ef90e929ba1a6a4322860285d97f40f4aa349c90329a91b0e8b55b8df0f4cb00` |
| Godot source console runner | `63b3b2208819714c9677fbfdd8217c5b7dee8ecf5f383502e826bc9e2227ff5a` |
| Existing bundled codec EXE | `8edfe84680a0182eaa4aa89a3d8b6c1ef377547c0476b033d11f6e0f210376cb` |

Evidence collected on Windows. Suggested next check after the PR author fixes the preset is an unchanged release re-export and production matrix. The keyboard trap and Read contrast need independent verification on the revised UI. [Evidence file hashes](SHA256SUMS).
