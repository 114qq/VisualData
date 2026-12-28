# #63 regression handoff

After a valid receipt, overwrite the output before readback. Also request close while a writer is blocked and let it exit without a receipt. Both must retain recovery state without reporting success or quitting. The normal late success case still quits once. The interleavings use a file barrier and a test double, not a physical storage failure.

Windows x64, Godot 4.6.3 headless. Run with VDCODE_PYTHON configured and an isolated profile. See run.txt (UTF-8, LF) and manifest.json. Software regression only. Hosted checks must run again on the new PR head before downstream integration.

`godot --headless --path godot/VDCodePrompt --quit-after 8500 --script res://tests/test_background_save.gd`
