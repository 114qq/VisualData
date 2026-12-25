# VDCode Prompt — Godot desktop and Web client

Godot 4.x UI client for the shared M001 implementation. The desktop UI uses the existing file-based codec bridge; Web builds use the native in-memory GDScript backend and browser file adapter.

## Development mode

When run from the Godot editor on desktop, the project uses the repository's Python bridge:
- Python interpreter: `VDCODE_PYTHON` if set, otherwise `python` on Windows or `python3` on macOS/Linux.
- Repository dependencies: install `requirements-decoder.txt`.
- The desktop production bridge calls the existing `make_card` and `decode_image` functions. Web exports do not require a Python sidecar and use the native in-memory backend described below.

## Native GDScript codec and Web file workflow

The experimental native M001 revision-0 implementation now provides byte, matrix, image, file and browser layers:

- `scripts/m001_codec_native.gd` — byte framing, GF(256), RS(255,223) encoding and error/erasure correction, header CRC, matrix layout, profile interleaving/permutation and known-grid matrix decoding.
- `scripts/m001_image_native.gd` — grayscale rendering/sampling, four-orientation search, portrait-card crop, PNG/JPEG/BMP in-memory image decoding and preflight raster-dimension limits.
- `scripts/m001_native_backend.gd` — `encode_file` / `decode_file` and `encode_bytes` / `decode_image_bytes`; generated images and recovered payloads are verified byte-for-byte.
- `scripts/m001_native_cli.gd` — headless JSON CLI with bridge-shaped encode/decode arguments.
- `scripts/m001_web_file_adapter.gd` — browser file picker via FileReader and file download via `JavaScriptBridge.download_buffer`; browser filesystem paths are never passed into the native codec.
- `scripts/main.gd` — Web Create/Decode routes use the native in-memory API; desktop editor and Windows release workflows retain the existing Python/bundled codec route.
- `tests/test_m001_codec_native.gd`, `test_m001_image_native.gd`, `test_m001_parity_native.gd`, and `test_m001_native_backend.gd` — deterministic native, file/buffer and Python parity suites.
- `export_presets.cfg` — separate `Web Native M001 Smoke` and `Web Native M001 Release` presets. The smoke-only test callback is not included in the release preset.

**Latest Godot 4.6.3 Linux + Windows + Web + Chromium CI passed:** [run #51757639938](https://github.com/114qq/VisualData/actions/runs/51757639938), tested head `1a7883daf479f9c4310abfe3fa564a39a424732c`.

- Linux: 168 PASS records, including 33 Python-generated PNG/JPEG fixtures decoded by GDScript, 8 native GDScript PNGs decoded by Python, and 31 file/buffer API assertions.
- Windows: 124 PASS records, including the 24 file/buffer API assertions and native JSON CLI byte-exact round trip with relative paths, reordered flags, explicit caller CWD and BOM-aware UTF-8 metadata.
- Web resource pack: 92,172-byte PCK containing the native codec, image adapter, file backend, CLI and browser adapter.
- Full Web exports: both Smoke and Release presets produce `index.html`, `index.js`, `index.wasm` (~36 MB) and `index.pck`.
- Chromium: browser text import (49 bytes), native decode of a selected VDCode image (43 exact bytes), and browser download through the GDScript save handler (43 exact bytes), plus a separate zero-byte download verified as an empty file. The non-smoke Release build also boots and does not expose the smoke-only save callback.

Run the native suites with Godot 4.6.3:

```sh
godot --headless --path godot/VDCodePrompt --script res://tests/test_m001_codec_native.gd
godot --headless --path godot/VDCodePrompt --script res://tests/test_m001_image_native.gd
godot --headless --path godot/VDCodePrompt --script res://tests/test_m001_parity_native.gd
godot --headless --path godot/VDCodePrompt --script res://tests/test_m001_native_backend.gd
```

Native headless CLI examples:

```sh
godot --headless --path godot/VDCodePrompt --script res://scripts/m001_native_cli.gd -- encode --input prompt.bin --output prompt.png --cwd "$PWD"
godot --headless --path godot/VDCodePrompt --script res://scripts/m001_native_cli.gd -- decode --image prompt.png --output recovered.bin --cwd "$PWD"
```

Export the Web Release preset from the project directory:

```sh
godot --headless --path godot/VDCodePrompt --export-release "Web Native M001 Release" build/web-release/index.html
```

Serve the exported directory over HTTP(S); do not open the HTML with `file://`. The current preset disables Web threads for simpler hosting. Desktop production selection of the native backend remains off pending independent review and Windows EXE/PCK acceptance. Desktop file writes now stage and verify bytes before atomic no-replace publication; concurrent-writer tests pass on Linux and Windows. Symlink/hardlink semantics still require independent review.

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
