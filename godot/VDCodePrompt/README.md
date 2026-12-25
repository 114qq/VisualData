# VDCode Prompt — Godot desktop client

Godot 4.x UI client for the shared M001 implementation. The UI has Create and Decode workflows connected to the file-based codec bridge.

## Development mode

When run from the Godot editor, the project falls back to the repository's Python bridge:
- Python interpreter: `VDCODE_PYTHON` if set, otherwise `python` on Windows or `python3` on macOS/Linux.
- Repository dependencies: install `requirements-decoder.txt`.
- The production bridge calls the existing `make_card` and `decode_image` functions; the separate experimental GDScript encoder prototype below is not wired into the production UI.

## Experimental native GDScript codec core

A separate, not-yet-integrated encoder prototype is available at `scripts/m001_codec_native.gd`. It implements deterministic M001 revision-0 matrix encoding (GF(256), RS parity generation, header CRC, frame/hash, interleave, permutation and matrix layout) in GDScript.

This prototype is **not** the production codec backend. The production Create/Read UI continues to use the Python reference bridge in the editor and the bundled standalone codec in exported builds. The prototype now includes byte-level RS error/erasure correction, known-grid matrix decoding, grayscale image rendering/sampling, four-orientation search, the repository's portrait-card crop, and PNG load/save. Godot 4.6.3 CI also cross-decodes GDScript-generated PNGs with the Python reference decoder and decodes a Python-generated card in GDScript. It still does not implement arbitrary geometric localization, perspective correction, camera capture or platform-specific host adapters.

Run its fixed golden-vector checks with Godot 4.6.3:

```sh
godot --headless --path godot/VDCodePrompt --script res://tests/test_m001_codec_native.gd
```

The expected headers, parity bytes and matrix digests are fixed reference values from the repository's A0 vectors. Do not switch the production UI to this prototype until the headless tests run, all grids/profiles and boundary cases are covered, and an independent cross-language review confirms exact Python/GDScript parity.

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
