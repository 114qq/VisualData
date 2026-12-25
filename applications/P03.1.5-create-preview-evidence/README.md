# P03.1.5 VDCode generation preview

- Task: [Issue #30](https://github.com/114qq/VisualData/issues/30).
- Base: `cd376e07187a2b0fcbec382fa7f4a6aafcb6715c` from [PR #42](https://github.com/114qq/VisualData/pull/42). Isolated branch: `codex/p030-create-card-preview`.
- Change: the default application scene shows the generated PNG and offers Copy image and Save PNG. The Windows clipboard stores the bitmap at full resolution. Save uses the same captured input bytes and codec with exclusive file creation. Canceling or completing Save returns to the preview.
- Environment: Windows x64 10.0.19045, Godot 4.6.3 stable, Python 3.10.11 for source tests, packaged codec from PR #42 for exported-app verification.
- Source runs: `Godot --headless --path godot/VDCodePrompt --script res://tests/<name>.gd` for each checked-in `test_*.txt`. All six exited 0. The FocusTextEdit test logs an anchor warning.
- Export: `Godot --headless --path godot/VDCodePrompt --export-release "Windows x64 Release" <output>/VDCodePrompt.exe`, exit 0. Package file hashes and export output are adjacent.
- Desktop observations: generated a card from 32 synthetic UTF-8 bytes in the Professional layout, copied it using the button, captured a 720×900 system clipboard bitmap, and saved `vdcode.png` in a new build directory. The packaged codec recovered all 32 bytes independently from each PNG. The first CLI attempt used `--input` and exited 2. The rerun used `decode --image <png> --output <file>` and exited 0 for both images.
- Limits and handoff: clipboard writing is implemented for Windows. No other desktop OS was exercised. The source test covers the shared generation path. Exported GUI evidence covers Professional. Follow-up review should check the Simple layout and translated UI when localization lands.
- Evidence status: observed software execution with synthetic inputs. Independent review pending.
