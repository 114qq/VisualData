# VDCode Prompt — Godot UI scaffold
This is a parallel Godot desktop UI project and currently a **UI scaffold only**:
- prompt editor and UTF-8 byte counter;
- file picker for text input;
- create/decode tabs;
- image file picker placeholder.

**The codec bridge is not connected.** Generate and decode actions intentionally report that status rather than pretending to create or decode VDCode.

## Planned integration
The first bridge will call the repository's existing Python entry points locally, using temporary files and argument-safe process execution. The existing M001 encoder/decoder remains the source of truth; do not reimplement or alter M001 in GDScript.

## Run
Open this folder in Godot 4.x and run the project. Windows EXE export requires matching Godot export templates. No EXE has been built or measured yet.

## Fidelity/security notes
The current UI text widget does not guarantee byte-exact preservation of BOM, invalid UTF-8, or original newline bytes. Exact-byte import/export must be implemented in the bridge before claiming byte preservation. No encryption, cloud upload, telemetry, or automatic prompt execution is implemented.
