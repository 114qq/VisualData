# Windows preview clipboard responsiveness · #69

OpenAI Codex · 2026-12-28 UTC. Branch `codex/visualdata-012-copy` from [#68 QA, f8b9c51](https://github.com/114qq/VisualData/commit/f8b9c519fdb1932027fd3a23274a5d8901cc0207). Product baseline [#66, 68c71a1](https://github.com/114qq/VisualData/commit/68c71a1aa49a3321f78990c839dc33fc1000ba8f). Implementation [6b65f99](https://github.com/114qq/VisualData/commit/6b65f9940fc70d3eac7c77efdf8aee9d3e851fef). Local state `executed-with-artifacts`. Independent review pending. [Evidence manifest](manifest.json).

## Why

Two Windows hosted trials of the unchanged #66 archive took [6,556,415 µs](https://github.com/114qq/VisualData/actions/runs/52195153575/job/161403789248) and [5,774,694 µs](https://github.com/114qq/VisualData/actions/runs/52201117908/job/161422889668) inside the Copy image callback. Both copied and pasted the expected seven-byte file successfully. The UI handler synchronously called the PowerShell process. These measurements do not establish typical desktop speeds or isolate the cost of any PowerShell operation.

## Implementation and boundaries

Reviewed the preview, shared asynchronous process handling, byte and PNG saving, exit handling, localization, Windows packaging, interchange audit and cross-process clipboard driver. The new job owns a snapshot of the verified PNG. File staging and helper launch are asynchronous. The UI polls bounded output, prevents double submission and keeps the preview closable. A successful exit and an explicit receipt are required for the success label. The clipboard helper verifies that an image was posted. The separate hosted reader and paste test check transfer and payload recovery.

Hiding a preview requests cancellation. A new preview or rebuilt UI must never display feedback for the previous one. A timeout or a malformed receipt is unconfirmed. Nothing restores or clears a clipboard already written. A clipboard change from another application during publication remains possible. OS-level hangs and abrupt termination are outside the cleanup guarantee. There is no Linux image copy button. No codec, research, protection or wire changes.

## Windows source checks

Windows 10 build 19045 x64, Godot 4.6.3 stable, Python 3.10.11. Fixed sample from [packaging](../../packaging/samples/binary.bin.png), no seeds. The [local test helper](../../godot/VDCodePrompt/tests/copy_job_fixture.py) reads the path as data and validates the PNG snapshot without executing the clipboard command. The operator's clipboard was untouched.

- [14 Godot suites](tests) require a successful exit, the expected marker, and no engine errors or warnings. [Background Copy](tests/background_copy-candidate.txt) covers delayed completion, overlapping button presses, failure, missing and invalid receipts, overflow, a retry, replaced previews, timeout, rebuild and shutdown. The 1.2-second delay fixture took 3.058 ms to submit and 1345.493 ms through completion. It processed 196 frames with a 6.965 ms maximum observed interval.
- [OpenGL run](driver/copy-gui-verified.txt) using a GeForce RTX 2060. [640×480](screens/copy-640x480.png) processed 81 frames, [1000×720](screens/copy-1000x720.png) processed 78. The first UI prototype repeated the progress caption. These screens now explain that the preview should stay open.
- [Godot driver syntax](driver/check-final.txt) and [three offline Python checks](driver/unit-final.txt) passed. The new package check uses the same-run successful interchange audit, requires the checkout SHA to match and verifies the archive and component digests before loading the product.

## Reproduction and handoff

Set `VDCODE_PYTHON` to the decoder interpreter and use a separate application profile. The stem before `-candidate` identifies the suite. For rendered evidence set `VDCODE_WORKFLOW_SCREENSHOTS` to a new folder.

```powershell
& $godot --headless --path godot/VDCodePrompt --quit-after 8500 --script "res://tests/test_$name.gd"
& $godot --rendering-driver opengl3 --quit-after 7000 --path godot/VDCodePrompt --script res://tests/test_background_copy.gd
& $godot --headless --path ci/desktop-interop --check-only --script $clipboardDriver
python -B ci/desktop-clipboard/test_trial.py
```

Local logs are LF-normalized and replace machine-specific paths with placeholders. The delayed helper is a simulation. See [#69](https://github.com/114qq/VisualData/issues/69) for the separate hosted run, actual PowerShell callback and total times. The reviewer should check shutdown, old preview isolation, clipboard ownership and the confirmation boundary. No manual desktop sign-off or physical testing claimed.
