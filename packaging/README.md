# VDCode standalone codec packaging (Windows x64)

This directory contains Windows one-folder build definitions for both the standalone codec helper and the Python/Tkinter desktop client.

## Build locally

On Windows with Python 3.11:

```powershell
python -m pip install -r requirements-decoder.txt
python -m pip install "pyinstaller>=6,<7"
pyinstaller --noconfirm --clean packaging/vdcode-codec.spec
.`dist\vdcode-codec\vdcode-codec.exe` --help
```

The spec uses PyInstaller one-folder mode and bundles OpenCV, NumPy, Pillow, and the repository's M001 modules. The end-user does not need a system Python installation.

## CI

Workflow `.github/workflows/vdcode-windows-codec.yml` builds on a Windows x64 runner and uploads a 14-day artifact with per-file sizes and SHA-256 hashes. This is a packaging smoke test, not a signed installer or clean-machine acceptance test.

## Limitations

- Dependency versions are currently resolved during the build; exact lockfile and reproducible-build work remains.
- The workflow builds only the codec helper, not the Godot EXE/PCK or combined installer.
- No code signing, antivirus reputation validation, Windows clean-VM install/uninstall test, or measured end-user startup/memory test is claimed.
- Build artifact size is measured by CI output manifest; no size estimate should be described as an actual measurement.

## Size study

The Windows workflow builds both `vdcode-codec` and `VDCodePrompt-Python` in one run. It writes `dist/BUILD-MANIFEST.json` with per-file byte sizes and SHA-256 values, plus total unpacked directory size. This is not a Godot build and does not yet measure a combined Godot installer.
