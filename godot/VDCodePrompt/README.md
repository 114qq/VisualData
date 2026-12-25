# VDCode Prompt — Godot desktop client

Godot 4.x UI client for the shared M001 implementation. The UI has Create and Decode workflows connected to the file-based codec bridge.

## Development mode

When run from the Godot editor, the project falls back to the repository's Python bridge:
- Python interpreter: `VDCODE_PYTHON` if set, otherwise `python` on Windows or `python3` on macOS/Linux.
- Repository dependencies: install `requirements-decoder.txt`.
- The production bridge calls the existing `make_card` and `decode_image` functions; the separate experimental GDScript encoder prototype below is not wired into the production UI.

## Experimental native GDScript codec core

A separate, experimental native M001 revision-0 implementation is available in:

- `scripts/m001_codec_native.gd` — byte framing, GF(256), RS(255,223) encoding and error/erasure correction, header CRC, matrix layout, profile interleaving/permutation and known-grid matrix decoding.
- `scripts/m001_image_native.gd` — grayscale matrix rendering/sampling, four-orientation search, portrait-card crop and PNG load/save.
- `scripts/m001_native_backend.gd` — isolated native file API for byte-exact PNG creation and image-to-file recovery, with overwrite/path guards.
- `scripts/m001_native_cli.gd` — headless JSON CLI with encode/decode arguments matching the existing file bridge.
- Web Native M001 Smoke export preset — exports all resources into a Web-target PCK for packaging checks.
- `tests/test_m001_codec_native.gd`, `tests/test_m001_image_native.gd`, `tests/test_m001_parity_native.gd`, and `tests/test_m001_native_backend.gd` — deterministic native, file API and cross-language regression suites.

**Latest Godot 4.6.3 Linux + Windows + Web-preset CI passed:** [run #51744827712](https://github.com/114qq/VisualData/actions/runs/51744827712). Both platforms passed the 18-assertion file API suite (empty payload, UTF-8 BOM/CRLF, 3313-byte max, 3314-byte rejection, overwrite refusal, case-insensitive Windows path alias rejection and exact byte recovery) and a native JSON CLI encode/decode smoke test with filesystem paths containing spaces. Linux also decoded 33 Python-generated PNG/JPEG fixtures in GDScript and eight GDScript-generated maximum-capacity PNGs with the Python reference decoder. The Windows job passed the native codec, image adapter, file API and CLI suites. The Web preset job exported a 79,264-byte Web-target PCK and verified all native GDScript resources are included. This is a resource-pack smoke test only; it is not a Web binary export or browser runtime test.

Run the native suites with Godot 4.6.3:

```sh
godot --headless --path godot/VDCodePrompt --script res://tests/test_m001_codec_native.gd
godot --headless --path godot/VDCodePrompt --script res://tests/test_m001_image_native.gd
godot --headless --path godot/VDCodePrompt --script res://tests/test_m001_parity_native.gd
godot --headless --path godot/VDCodePrompt --script res://tests/test_m001_native_backend.gd
```

Native headless CLI examples (the script returns one JSON result line):

```sh
godot --headless --path godot/VDCodePrompt --script res://scripts/m001_native_cli.gd -- encode --input prompt.bin --output prompt.png
godot --headless --path godot/VDCodePrompt --script res://scripts/m001_native_cli.gd -- decode --image prompt.png --output recovered.bin
```

This prototype is **not the production codec backend**. The isolated `m001_native_backend.gd` now provides tested file-facing `encode_file` / `decode_file` operations, and `m001_native_cli.gd` exposes a matching headless JSON CLI. Neither is wired into the app. The production Create/Read UI continues to use the Python reference bridge in the editor and the bundled standalone codec in exported builds. The prototype does not yet provide arbitrary geometric localization, perspective correction, camera capture, browser/WeChat host adapters, or accepted Windows/Web binary exports or browser runtime. The current Web preset only verifies resource-pack inclusion; browser file-picker/download adapters remain future work. Keep Python as the reference oracle and do not switch the production UI until platform validation and independent review are complete.

## Exported application mode

An exported build does **not** search PATH for Python. It expects the standalone codec beside the application:
- Windows: `codec/vdcode-codec.exe`
- macOS: `../Resources/codec/vdcode-codec` relative to the executable directory
- Linux: `codec/vdcode-codec`

If the bundled codec is missing, the exported application reports that VDCode must be repaired or reinstalled. The existing Windows packaging workflow builds the codec and Python/Tkinter distributions. The local Godot release export script assembles a separate EXE + PCK + codec distribution.

## Run and export

Open this folder with Godot 4.6.3 stable for development. Windows release uses the matching official 4.6.3.stable export templates; acquire them from the [official release archive](https://godotengine.org/download/archive/4.6.3-stable/). From the repository root, first build the one-folder codec using `packaging/vdcode-codec.spec`, then export to a new directory:

```powershell
.\packaging\export-godot-windows.ps1 -GodotExe 'C:\path\Godot_v4.6.3-stable_win64_console.exe' -CodecDirectory 'dist/vdcode-codec' -OutputDirectory (Join-Path (Get-Location) 'dist/VDCode-Godot-Windows-x64')
```

Distribute the complete directory containing `VDCodePrompt.exe`, `VDCodePrompt.pck`, optional console wrapper `VDCodePrompt.console.exe` and complete sibling `codec/` folder. Launch `VDCodePrompt.exe` normally. Do not copy only the codec EXE without its PyInstaller runtime files. The export preset does not embed the PCK or enable signing.

For automated bundled-runtime acceptance, repeat the script with `-Acceptance` and a different output directory. This creates a separate QA-only exported PCK whose startup scene instantiates the same main UI and exercises its existing codec subprocess path with synthetic exact-byte fixtures. The normal release PCK excludes the QA scene. Run its console wrapper with `--headless`; a separate directory containing only the QA EXEs and PCK can run `--headless -- --missing-codec` to validate the repair error. Keep the acceptance package separate from the distributable app.

The actual Windows export and runtime results are recorded in [P03.5 Codex acceptance](../../applications/P03.5-codex-godot-export-acceptance-v0.1.md). Clean-machine and physical-channel validation remain separate.

## Fidelity and security notes

- Valid UTF-8 imports retain an original byte snapshot, including BOM, CRLF/LF/mixed line endings and empty content. Generating without edits uses those exact bytes. An edit switches permanently to the editor text encoded as UTF-8, with its displayed line endings and no automatically added BOM; the byte counter reflects the bytes actually generated. Invalid UTF-8 imports clear stale state and disable generation until a valid import or new text.
- Decoded bytes can be saved exactly.
- Processing is local. No encryption, cloud upload, telemetry, or automatic prompt execution is implemented.
- Do not treat visual encoding as encryption or sender authentication.
