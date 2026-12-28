# VDCode Prompt — Godot desktop client

Godot 4.x UI client for the shared M001 implementation. The UI has Create and Decode workflows connected to the file-based codec bridge.

## Development mode

When run from the Godot editor, the project falls back to the repository's Python bridge:
- Python interpreter: `VDCODE_PYTHON` if set, otherwise `python` on Windows or `python3` on macOS/Linux.
- Repository dependencies: install `requirements-decoder.txt`.
- The bridge uses `make_card` and the application decoder's `load_raster` and `decode_raster` functions. Build the sidecar from this revision for the optional `--inspect-raster` argument used by the Read page.

## Inspect a read

Professional Read shows the grayscale raster consumed by the decoder beside the
recovered bytes. Drag the divider to resize the panels. Grid toggles the verified
region. Zoom in to see cell boundaries, then hover to highlight the actual
central sampling patch. The grid label counts the symbol modules, with four
additional border modules per edge in the sampled area. The angle describes the
counterclockwise correction applied to the matrix. Each trial checks one grid
size and orientation within one region. A failed search leaves the current image
available for inspection and disables Save.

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

Distribute the complete directory containing `VDCodePrompt.exe`, `VDCodePrompt.pck`, optional console wrapper `VDCodePrompt.console.exe` and complete sibling `codec/` folder. Build the bundled codec from the same revision as the Godot project so the app has compatible save commands. Launch `VDCodePrompt.exe` normally. The export preset does not embed the PCK or enable signing.

For automated bundled-runtime acceptance, repeat the script with `-Acceptance` and a different output directory. This creates a separate QA-only exported PCK whose startup scene instantiates the same main UI and exercises its existing codec subprocess path with synthetic exact-byte fixtures. The normal release PCK excludes the QA scene. Run its console wrapper with `--headless`; a separate directory containing only the QA EXEs and PCK can run `--headless -- --missing-codec` to validate the repair error. Keep the acceptance package separate from the distributable app.

The actual Windows export and runtime results are recorded in [P03.5 Codex acceptance](https://github.com/114qq/VisualData/blob/5a6de164470ad7a537fd948f369e4c51a3c29718/applications/P03.5-codex-godot-export-acceptance-v0.1.md). Clean-machine and physical-channel validation remain separate.

## Fidelity and security notes

- Professional card previews include a source-image inspector with Fit, 1:1, pointer-centered zoom, pan and pixel RGB readout. The display transformations leave the original generated PNG available for saving and clipboard use. Simple view presents the card directly.
- Valid UTF-8 imports retain an original byte snapshot, including BOM, CRLF/LF/mixed line endings and empty content. Generating without edits uses those exact bytes. An edit switches permanently to the editor text encoded as UTF-8, with its displayed line endings and no automatically added BOM; the byte counter reflects the bytes actually generated. Invalid UTF-8 imports clear stale state and disable generation until a valid import or new text.
- The codec publishes complete generated PNGs and recovered files without replacing existing files. On POSIX, the destination filesystem must support hard links. Exported acceptance exercises the saved bytes through the same Read page handler as the release.
- Processing is local. No encryption, cloud upload, telemetry, or automatic prompt execution is implemented.
- Do not treat visual encoding as encryption or sender authentication.
