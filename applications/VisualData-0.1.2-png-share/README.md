# #53 / #69 · PNG file transfer and closing during Copy image

Base [664bd2806f2504d09c10e7fea32e07489a776ae6](https://github.com/114qq/VisualData/commit/664bd2806f2504d09c10e7fea32e07489a776ae6) under Draft #73. Codex, model version unrecorded. [Review request](https://github.com/114qq/VisualData/issues/53). This handoff covers software behavior on Windows x64. The hosted reports in the PR must be tied to the updated head separately.

## Behavior and bounds

- Each generated PNG is read again locally. Copy only that file to a fresh Unicode filename, drop it into Read, require immediate stale-state invalidation and verify the saved bytes. The desktop workflow covers empty, binary, UTF-8 with original line endings and full capacity. The bridge additionally writes one grayscale PNG at Pillow compression levels 0 and 9. Both changed the file bytes while preserving the actual decoder raster and payload. Scope is original file attachments. No platform upload, optical capture or visual AI guarantee.
- Copy owns the window close policy exclusively while publishing. A normal close requests cancellation and polls across frames. Do not release a live job's directory or join a running launcher on that path. Reap any late child before exit. A second request during the two-second grace does not extend it. After expiry, cancel the automatic exit intent and keep polling. Retry close after cleanup. A direct scene teardown still must join owned threads. The OS may stall file I/O or process creation indefinitely. No bounded process-exit guarantee. See [Godot Thread lifecycle](https://docs.godotengine.org/en/4.6/classes/class_thread.html).
- Block preparation or the return of a real launcher with a semaphore. Require eight live frames before release, no duplicate publisher and a cancelled receipt. A watchdog makes a blocked test fail. The ordinary fixture checks submission <100 ms and longest gap <250 ms with more than 25 frames. Raw samples are diagnostics on this machine. Rendered tests use a synthetic helper without system clipboard writes. Only Windows offers image copy. Re-pin #68 to new Windows and Linux artifacts for independent clipboard checks.

## Executed commands

Windows x64, Godot 4.6.3 stable official 7d41c59c4, CPython 3.10.11, Pillow 12.3.0, OpenCV 5.1.0, NumPy 2.2.6. Isolated APPDATA and VDCODE_PYTHON set to the decoder interpreter. No random fixtures. Run from repository root.

- For each NAME in passed/NAME-share.txt except workflow, run `godot --headless --path godot/VDCodePrompt --quit-after 30000 --script res://tests/test_NAME.gd`.
- `python -u test_codec_bridge.py` with the source bridge.
- For test_background_copy and test_product_workflow, run `godot --rendering-driver opengl3 --quit-after LIMIT --path godot/VDCodePrompt --script res://tests/NAME.gd` with VDCODE_WORKFLOW_SCREENSHOTS set. LIMIT 20000 for copy and 30000 for workflow. Selected captures in screens.
- All 14 logs in passed end with exit 0 and were checked for errors. Logs normalized to UTF-8, LF and stripped trailing spaces. inputs.json records the tested edits as SHA-256 over LF file content. manifest.json covers local evidence.

## Retained failures

The first close test queried a label after WM close freed the preview. Godot emitted script errors even with exit 0. Assert a cancellation receipt instead. A new wrapping hint initially expanded the dialog past the viewport. Seed the initial text width. Next, the advanced inspector still overflowed on a narrow toolbar. Let the canvas shrink and use the dialog's own foreground color. The final language regression checks both layouts at 640 × 480 in each catalog language. See previous for these intermediate failures. No claim of manual desktop acceptance.
