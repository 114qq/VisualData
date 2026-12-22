# VDCode Prompt — Godot UI scaffold
This is a parallel Godot desktop UI project. It now has a local file-based Python codec bridge for plain-mode generation and decoding, but the Godot project still requires a Godot 4.x editor/runtime check:
- prompt editor and UTF-8 byte counter;
- file picker for text input;
- create/decode tabs;
- image file picker placeholder.

The UI invokes `vdcode_codec_bridge.py` through the local Python interpreter. Set `VDCODE_PYTHON` if the interpreter is not named `python` (Windows) or `python3` (macOS/Linux). Install the repository's `requirements-decoder.txt` first. This development bridge is not yet a self-contained packaged app; end-user packaging must bundle a compatible Python runtime/dependencies or replace the bridge with a native shared codec library.

## Planned integration
The first bridge will call the repository's existing Python entry points locally, using temporary files and argument-safe process execution. The existing M001 encoder/decoder remains the source of truth; do not reimplement or alter M001 in GDScript.

## Run
Open this folder in Godot 4.x and run the project. Windows EXE export requires matching Godot export templates. No EXE has been built or measured yet.

## Fidelity/security notes
The current UI text widget does not guarantee byte-exact preservation of BOM, invalid UTF-8, or original newline bytes. Exact-byte import/export must be implemented in the bridge before claiming byte preservation. No encryption, cloud upload, telemetry, or automatic prompt execution is implemented.
