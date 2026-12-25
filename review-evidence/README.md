# P03.1.3 #30 / PR #41 — Windows release UI and DPI acceptance

Pinned PR #41 head `2bd187ef2e0b01ce384b5c49b8ee56aefba8a7b3`. Compared with prior tested `923aa76`; the delta adds a sentinel to the source focus test. Fresh release built from the pinned checkout. Windows 10 Pro x64 build 19045, 1920×1080 monitor, Godot `4.6.3.stable.official.7d41c59c4`. Windows display scaling started at 125% and was restored to 125% after the test.

## Actual execution

- `packaging/export-godot-windows.ps1 -GodotExe <Godot 4.6.3 console> -CodecDirectory <existing standalone codec folder> -OutputDirectory dist-final`, exit 0. [Export log](export.txt) lists `focus_text_edit.gdc` and its resource remap.
- `dist-final/VDCodePrompt.console.exe --headless --quit-after 3`, exit 0 with no script errors. [Startup log](startup.txt) · [Exit codes](exit-codes.txt).
- `dist-final/VDCodePrompt.exe --resolution 960x640`, relaunched after every scale change. Window captures including chrome were 962×672, 770×543 and 641×457 at 100%, 125% and 150%, respectively. These capture sizes reflect screenshot scaling.
- EXE SHA-256 `91724f15024a3a545e28ccd83134403d31ce2323a38e51c95e4dfa282f732ab6`; PCK `435ac0bc73b7664a3b284edf10ba5c0d38c6e2066bfb15a847852fc1116cc6e1`; bundled codec `8edfe84680a0182eaa4aa89a3d8b6c1ef377547c0476b033d11f6e0f210376cb`. [Hash log](production-sha256.txt).
- Synthetic Create input: `VDCode final DPI sample 41`, 26 UTF-8 bytes. Synthetic Read input: pre-generated 31-byte BOM/CRLF fixture card. PNG SHA-256 `61edc59b13c48eddd7c84c9c840696ac3cd6099881dcd3e3fd780d43f99a9c63`; decoded status shows the expected payload SHA-256 `2ba8674f71d9a36821004e64a9ad08fa04364f381615842fd4d983a6a79a4f19`. Opened the card through the shipped app at each scale.

## Results

| Check | Result | Evidence and scope |
| --- | --- | --- |
| Release export, startup, both styles | PASS | Test ran on the exported EXE/PCK. |
| 100% / 960×640 / Professional and Simple | PASS | Create empty/populated and Read empty/success visible, with controls and status unobstructed in the sampled states. |
| 125% / 960×640 / Professional and Simple | PASS | Same four states, no overlapping or clipped primary controls. |
| 150% / 960×640 / Professional and Simple | PASS | Same four states, no overlapping or clipped primary controls. |
| Create text and count | PASS | At each scale, typed in the active editor, confirmed 26 bytes and checked retention in the other style. |
| Create Tab / Shift+Tab traversal | PASS at 125% | Both styles: Tab from editor moved focus out; Shift+Tab returned to editor, then moved to Import. Count remained 26. Generate identification is supported by the return path and prior 18-assertion regression; screenshots show the editor losing focus. Independent key traversal at 100% and 150% was NOT RUN. |
| Read success text | PASS visually | Expected two lines were legible in unfocused Read preview in both styles at all three scales. A keyboard input attempt at 100% opened transient IME composition; cancel restored the visible original and status. Committed IME behavior and formal WCAG contrast were NOT RUN. |
| Read focus reaches Save | PASS in sampled routes | At 125%, Shift+Tab from recovered content reached Save in both styles, and Tab returned to the preview in Simple. At 100% Professional, Shift+Tab reached Save as well. Remaining Read traversal routes were NOT RUN. |
| Focused secondary button label legibility | FAIL | When Import or Save receives focus, its label becomes near-white on white, even though the teal focus border is visible. Observed on Professional and Simple at 125% and Professional Save at 100%. In `main_redesign.gd:464–467` the theme sets normal, hover, pressed and disabled text colors; there is no focus-specific color override in that block. |
| Long-path overwrite, reader, camera | NOT RUN | Outside the performed interaction matrix. Full codec edge and disk-save matrix was not repeated under this final GUI-only handoff. |

There are 24 state captures and 7 focus captures. Useful examples: [Professional Read, 100%](100-professional-read-success.jpg), [Simple Read, 150%](150-simple-read-success.jpg), [focused Professional Import](125-professional-shift-tab-import.jpg), [focused Simple Save](125-simple-save-focus.jpg). [Committed evidence SHA-256 manifest](SHA256SUMS).

No product source, project settings, packaging or PR branch changes. Independent follow-up for the PR author is to fix secondary button text contrast in its focused state and retest the captured interaction.
