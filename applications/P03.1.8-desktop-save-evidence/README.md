# P03.1.8 Desktop file publication and PNG save timing

- Task [Issue #30](https://github.com/114qq/VisualData/issues/30). Base `4c592094e9037d4f9e03883a762e06512594c814` from [PR #46](https://github.com/114qq/VisualData/pull/46). Worktree branch `codex/p030-atomic-desktop-save`.
- Godot Read sends the verified bytes through the bundled codec for exclusive publication. A collision gets a translated refusal. A write error leaves the decoded result available for another destination. The save picker no longer asks for overwrite confirmation when the operation only accepts new files.
- The bridge stages PNG and binary outputs beside the destination and publishes the finished file through a no-replace rename on Windows or hard link on POSIX. The two copy commands skip the image-processing imports used for encoding and decoding. POSIX destinations require hard-link support.
- The separate `-Acceptance` package now handles the redesigned startup scene and exports the language catalog. Its runtime log proves the exported Read page decoded a synthetic card and its actual file-selected handler saved the exact recovered bytes using the sibling packaged codec.
- Local environment was NTFS on Windows x64 10.0.19045, Godot 4.6.3 stable, Python 3.10.11 and PyInstaller 6.22.3. Seven Godot source tests, source and packaged bridge tests, standalone codec fidelity tests, Windows release startup and the separate acceptance runtime all exited 0. The focus-only source test emitted its existing size-overridden warning. The export acceptance drove Godot dialog signals headlessly. Real mouse, Windows Explorer drag and physical channels were outside these runs.

## Reproduction

- `python test_codec_bridge.py` and `python test_codec_bridge.py --codec-exe <build>/codec/vdcode-codec.exe` cover both source and packaged behavior. They check exact bytes, existing destination refusal, two concurrent saves to one location, zero-byte saves, PNG byte identity and cleanup. The source-only failure injection writes an incomplete stage and raises before publication.
- `python test_packaged_codec.py --exe <build>/codec/vdcode-codec.exe` verifies archived codec round trips on the standard six fixtures.
- `Godot --headless --path godot/VDCodePrompt --script res://tests/<name>.gd` corresponds to each `test_*.txt`. The release export log uses the `Windows x64 Release` preset. The release console boot runs four headless frames.
- `python -m PyInstaller --noconfirm --distpath <build-dist> --workpath <build-work> packaging/vdcode-codec.spec` builds the bundled codec. The exact release binaries and candidate ZIP are identified in `windows-package-sha256.txt`.
- `packaging/export-godot-windows.ps1 -GodotExe <console executable> -CodecDirectory <build>/codec -OutputDirectory <new QA folder> -Acceptance` builds the separate QA PCK. Run its console with `--headless --quit-after 10` and check the `Export acceptance failures: 0` marker.

## Observed package timings

Ran [measure_bridge.py](measure_bridge.py) against each Windows codec binary with three sequential trials for each synthetic payload size. Elapsed time includes process startup. The measured samples are local observations rather than release performance guarantees.

| Synthetic payload | Previous PNG save median | Candidate PNG save median | Candidate decode median |
| --- | ---: | ---: | ---: |
| 26 bytes | 367.65 ms | 250.92 ms | 3282.64 ms |
| 3313 bytes | 358.20 ms | 251.21 ms | 3322.72 ms |

The polling probe observed an empty destination during encoding in all six previous runs. It observed no incomplete destination in the six candidate runs. Both packages recovered the original bytes in all measured trials. The timing JSONL includes raw samples, executable SHA-256 and the observed intermediate destination sizes.

## Next engineering task for ChatGPT

The desktop bridge runs synchronously in the UI callback. The packaged decode median was about 3.3 seconds on both fixtures. Move the decode process and temporary-file preparation to a single background worker. Deliver status and verified bytes on the Godot main thread and bind each completion to its request generation. Preserve stale-result rejection and keep Save disabled until the current result is verified. Validate with a deliberately slow fixture and a real packaged UI run, measuring responsiveness and testing failure cleanup and repeated input. The timing data here measures the child process wall time without measuring UI frame gaps.
