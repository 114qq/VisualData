# P03.1.3 #30 / PR #40 — Godot focus and Windows export follow-up

Base `dfac240ef36a156f400c5f30bf8b3f6daddb302a` (PR #40). Windows 10 Pro x64 build 19045; Godot `4.6.3.stable.official.7d41c59c4`.

- Removed calls to an undefined parent GDScript virtual method. The control consumes plain Tab and Shift+Tab for traversal and leaves other input to native TextEdit processing. Repeated Tab events received by the editor are consumed without inserting text.
- The first local export after the parser fix still failed to load the preloaded focus script. Kept the [first launch log](first-export-startup.txt). Explicitly included the script in the Windows scene-filtered export, then rebuilt using the existing standalone codec.
- Source import and startup passed with no script errors. The focus regression uses actual viewport input dispatch on both style layouts and passed 18 checks for typing, forward/reverse traversal, and read-only navigation. [Focus log](focus.txt).
- The previously published #38 review harness was reused with the real bundled codec. It passed 26 source assertions across the two styles, including the BOM/CRLF fixture, capacity boundary, exact save, invalid image clearing, and existing-file refusal. See the [review harness](https://github.com/114qq/VisualData/blob/d7e173b8529300f936060d9a84a0209801a6abf8/review-evidence/review-harness.gd.txt) and [new run](source-workflow.txt).
- The final Windows export and startup both exited 0, with no script errors. Launched the production EXE at 125% scaling and requested 960×640. The Professional editor accepted a 17-byte synthetic string. After Tab the editor lost focus and the byte count was still 17. [Production capture](professional-generate-focus.jpg), [export log](export.txt), [startup log](export-startup.txt), [EXE/PCK/codec hashes](export-sha256.txt).
- The exported console probe with an external `--script` argument produced no test assertions. It is retained as [probe output](export-focus.txt) and does not count as executed focus coverage. The full production workflow and cross-DPI matrix were not completed for this patch.

Commands from the isolated worktree, with `GODOT` denoting the installed Godot console executable:

- `GODOT --headless --path godot/VDCodePrompt --editor --import --quit`
- `GODOT --headless --path godot/VDCodePrompt --script res://tests/test_focus_traversal.gd`
- `GODOT --headless --path godot/VDCodePrompt --quit-after 3`
- `packaging/export-godot-windows.ps1 -GodotExe <GODOT> -CodecDirectory <existing codec folder> -OutputDirectory dist-focus-fixed`
- `dist-focus-fixed/VDCodePrompt.console.exe --headless --quit-after 3`
- The #38 workflow harness used a disposable fixture directory and a copy of Godot beside the bundled codec, with `--headless --path godot/VDCodePrompt --script <harness>`.
