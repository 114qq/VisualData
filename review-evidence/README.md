# P03.1.3 #30 / PR #40 — Windows retest blocked by GDScript parse error

Reviewed exact PR #40 head `dfac240ef36a156f400c5f30bf8b3f6daddb302a` with ancestor `cd11bdd53f7d9eb7d1cc2d5cc7727a4cacfce048` (PR #38). Source was checked out in a fresh, detached worktree. Windows 10 Pro x64 build 19045; installed Godot console binary reports `4.6.3.stable.official.7d41c59c4`.

| Check | Status | Observation |
| --- | --- | --- |
| Windows preset source inspection | PASS | `export_presets.cfg:9` includes `res://scenes/main_redesign.tscn`, matching `project.godot:5`. |
| Source import and startup | FAIL | Both Godot commands returned exit 0, and both logs contain parse/compile errors. `focus_text_edit.gd:10` and `:21` call `super._gui_input(event)`. Godot reports that the parent virtual function has no definition. Startup also reports that the failed script has no `new` at `main_redesign.gd:241`. The error-aware shell check exited 2. |
| Fresh Windows export and exported startup | NOT RUN | The handoff required stopping on a parse failure. No new EXE/PCK was emitted and no product artifact hash applies to PR #40. |
| Source/exported Create and Read, exact bytes and refusal, keyboard, contrast, DPI matrix and screenshots | NOT RUN | Startup did not build the application. |
| Long-path dialogs, assistive technology, physical camera | NOT RUN | Outside the executed check. |

Actual commands, with `GODOT` standing for the installed Windows 4.6.3 console executable:

- `GODOT --version` → `4.6.3.stable.official.7d41c59c4`
- `GODOT --headless --path godot/VDCodePrompt --editor --import --quit` ([log](01-import.txt))
- `GODOT --headless --path godot/VDCodePrompt --quit-after 3` ([log](02-startup.txt))

No product or settings edits. No scaling change. Re-run parsing and exported startup against a newly authorized head once the focus handler compiles. The ordinary editing and focus behavior still needs hands-on proof. [Evidence file hashes](SHA256SUMS).
