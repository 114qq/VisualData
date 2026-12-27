# VisualData 0.1 desktop handoff · #53 / PR #55

[Quick start and limits](../../packaging/VisualData-QUICKSTART.txt) · [Sample file](../../packaging/samples/binary.bin) · [Sample card](../../packaging/samples/binary.bin.png) · [Recovered bytes](recovered.bin) · [SHA-256 evidence](manifest.json)

## Scope and provenance

- Codex, OpenAI. Model build unknown. Tested on 2026-12-27. Status **executed with artifacts** on Windows. Independent review of the final head is pending.
- Branch `codex/visualdata-01-workflow` started at #52 `b432eb20d3c21d658c05ad2bd5a5761e5b564ea7`. The observed main baseline was `71940589dad9eb58b82ce35c24534aff9ed3f761`. No change to main, M001 wire data, decoder policy or default codec.
- Inspected the desktop bridge, decoder and renderer, both Godot controllers, decode job, inspector, translations, export and CI. [Scope decision](https://github.com/114qq/VisualData/issues/53#issuecomment-8116074710) and [review](https://github.com/114qq/VisualData/pull/55#issuecomment-8116214958).
- [5667530](https://github.com/114qq/VisualData/commit/5667530143a2ffa9d8b3be0483b547b9b831806b) verifies the staged card. [e5366d9](https://github.com/114qq/VisualData/commit/e5366d9c60e8ee386932c8ecb9b0ae1022e75e2b) integrates the desktop UI. [6b08711](https://github.com/114qq/VisualData/commit/6b08711592058d2758cadcf1d8df28476fffbf02) binds the PNG and payload digests to the preview. Tested packaging and UI harness at [65409d0ed52ab7dfe1295f582ee45d7f305c7754](https://github.com/114qq/VisualData/commit/65409d0ed52ab7dfe1295f582ee45d7f305c7754).
- The first published head e5366d9 passed [Linux and desktop](https://github.com/114qq/VisualData/actions/runs/52083234868), [Windows UI and QA export](https://github.com/114qq/VisualData/actions/runs/52083234905) and [packaged codec](https://github.com/114qq/VisualData/actions/runs/52083234866). Use the latest PR checks for subsequent commits. CI builds and local builds have separate hashes.

## Observed desktop behavior

The file path never places arbitrary input bytes in the editor. A small read-only hex summary shows up to 64 bytes. An untouched text import preserves its exact byte snapshot. After editing, the visible text supplies the UTF-8 bytes. The bridge reopens and decodes the staged PNG, compares bytes, and reports SHA-256 digests. The UI validates both payload digests against the source and the PNG digest against the actual preview buffer before offering Save. A new read invalidates the earlier payload. Exact export refuses an existing destination.

All fixtures are synthetic and deterministic. The 7-byte file is `00 ff 80 0d 0a 41 00`. The full file uses byte `i % 256` for indices 0 through 3312. Rejections include a 3314-byte file, over-limit typed UTF-8, malformed text, modified PNG and incomplete verification metadata. The sample source and recovered file both have SHA-256 `ba09cf45aa551fad969c68a21ca6586ced61e2e35bfa1d06970b83ae9e6a6c2e`.

| Rendered viewport | Create | Verified preview | Read |
|---|---|---|---|
| 1000 × 720 | [Create](screens/create-1000x720.png) | [Preview](screens/preview-1000x720.png) | [Read](screens/read-1000x720.png) |
| 640 × 480 | [Create](screens/create-640x480.png) | [Preview](screens/preview-640x480.png) | [Read](screens/read-640x480.png) |

## Reproduction and results

Windows 10 x64 build 19045, Godot 4.6.3 official 7d41c59c4, OpenGL 3.3 on GeForce RTX 2060, CPython 3.10.11, OpenCV 5.1.0, NumPy 2.2.6, Pillow 12.3.0, PyInstaller 6.22.3. The build used an existing Python virtual environment and a separate PyInstaller tools directory. The commands below use short path names for the corresponding local inputs and new output directories.

```powershell
python -B test_codec_bridge.py
$env:VDCODE_PYTHON = (Get-Command python).Source
godot --headless --path godot/VDCodePrompt --script res://tests/test_product_workflow.gd
python -m PyInstaller --clean --noconfirm --distpath dist-release --workpath build-release packaging/vdcode-codec.spec
pwsh -File packaging/export-godot-windows.ps1 -GodotExe $godot -CodecDirectory dist-release/vdcode-codec -OutputDirectory candidate
pwsh -File packaging/export-godot-windows.ps1 -GodotExe $godot -CodecDirectory dist-release/vdcode-codec -OutputDirectory candidate-qa2 -Acceptance
# Extract a ZIP of the candidate directory contents to a fresh VisualData-0.1 folder.
pwsh -File packaging/test-windows-desktop.ps1 -ReleaseDirectory VisualData-0.1 -AcceptanceDirectory candidate-qa2 -LogDirectory logs
# In a separate process with Python environment overrides cleared and a fresh APPDATA
$env:PATH = "$env:SystemRoot\System32"
$env:VDCODE_WORKFLOW_SCREENSHOTS = (Resolve-Path capture).Path
& ./candidate-qa2/VDCodePrompt.console.exe --rendering-driver opengl3 --quit-after 5000
```

- [Source bridge](logs/bridge-final.txt) and [Godot source workflow](logs/source-release.txt) exited 0. The latter printed 82 PASS lines. [Standalone codec checks](logs/local-codec.txt) ran with `python -B test_codec_bridge.py --codec-exe <unpacked>/codec/vdcode-codec.exe` on the preceding 6b08711 archive using the same sidecar. This check uses a Python driver.
- [Sidecar build](logs/codec-release.txt), [release export](logs/export-candidate.txt) and [fixed QA export](logs/export-candidate-qa2.txt) exited 0. PyInstaller warned that pytest was unavailable for NumPy's f2py test submodules.
- [Local ZIP](logs/release-zip.txt) contains 1,287 files. CRC and every extracted SHA-256 matched. Size 115,958,930 bytes, SHA-256 `e9c983de36786e43248c00c37407ccbfcf16eeea3c694ca6f7d6560a3c27f548`.
- [Sanitized PATH](logs/windows-sanitized.txt) exited 0. Only System32 was on PATH. No python.exe, python3.exe or py.exe resolved. The release PCK launched in a fresh profile. Its sidecar encoded the supplied file and recovered both the generated card and the distributed example. The QA export used matching runtime and codec executables with a separate PCK to drive the full Create → preview → Save PNG → Read → Save exact bytes UI flow.
- [Non-headless QA run](logs/gui-release.txt) exited 0 with 118 PASS lines, six actual viewport captures and [empty stderr](logs/gui-release-stderr.txt). UI actions used Godot signals and test file selections. The five generation observations including progress frames ranged from 739 to 1,090 ms under concurrent test load. These are individual timings. Read continued processing frames.

## Failures and limitations

- [Before the fix](logs/bridge.txt) a valid card containing different bytes was accepted. The new regression failed with exit 1 on the baseline. Wrong content and an invalid PNG both failed closed after the fix.
- [First sandbox run](logs/product_workflow.txt) logged an OS certificate store error despite exit 0. [Outside-sandbox rerun](logs/product-v1.txt) was clean. An initial PATH check stopped with exit 1 because the Windows directory contained py.exe. Restricting the test process to System32 fixed it.
- [External --script probe](logs/clean-try.txt) exited 0 without test output. It does not establish behavior. The first shared QA scene [failed to load](logs/gui-acceptance-stderr.txt) because two transitive test scripts were absent. Its window was closed and the [process returned 0](logs/gui-acceptance.txt) but the harness failed with exit 1. Explicit QA-only includes and required success lines now catch this case.
- The Windows host has Python installed outside the test PATH. No fresh OS, independent manual usability session, hardware scan or physical experiment was performed. Release candidate only. M001 rev0 supports 0–3313 plain bytes with maximum recovery. No encryption, detect-only policy, Web or mobile validation.
- Next are [Linux packaging #56](https://github.com/114qq/VisualData/issues/56) and [cancellable background Create #57](https://github.com/114qq/VisualData/issues/57). Create currently blocks during the synchronous codec call. Keep [#58](https://github.com/114qq/VisualData/issues/58) separate from production. Owner approval is required before merging.

Logs use normalized line endings, stripped terminal formatting and abbreviated local paths. Hashes cover repository file bytes.
