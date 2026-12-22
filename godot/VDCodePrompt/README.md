# VDCode Prompt — Godot desktop client

Godot 4.x UI client for the shared M001 implementation. The UI has Create and Decode workflows connected to the file-based codec bridge.

## Development mode

When run from the Godot editor, the project falls back to the repository's Python bridge:
- Python interpreter: `VDCODE_PYTHON` if set, otherwise `python` on Windows or `python3` on macOS/Linux.
- Repository dependencies: install `requirements-decoder.txt`.
- The bridge calls the existing `make_card` and `decode_image` functions; M001 is not reimplemented in GDScript.

## Exported application mode

An exported build does **not** search PATH for Python. It expects the standalone codec beside the application:
- Windows: `codec/vdcode-codec.exe`
- macOS: `../Resources/codec/vdcode-codec` relative to the executable directory
- Linux: `codec/vdcode-codec`

If the bundled codec is missing, the exported application reports that VDCode must be repaired or reinstalled. The packaging workflow currently builds the codec and Python/Tkinter distributions, but it does not yet export or assemble the Godot EXE/PCK/installer.

## Run and export

Open this folder with Godot 4.x and run the project. A Godot export requires the matching Godot export templates. No Godot EXE/PCK or combined installer is claimed as built until a Windows export and runtime test are recorded.

## Fidelity and security notes

- Prompt text in the Godot editor is UTF-8 encoded before being passed through a temporary file. The text widget may normalize BOM or newline details; use the Python client for strict source-byte preservation.
- Decoded bytes can be saved exactly.
- Processing is local. No encryption, cloud upload, telemetry, or automatic prompt execution is implemented.
- Do not treat visual encoding as encryption or sender authentication.
