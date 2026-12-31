# VDCode standalone codec packaging (Windows x64)

This directory contains Windows one-folder build definitions for both the standalone codec helper and the Python/Tkinter desktop client.

## Build locally

On Windows with Python 3.11:

```powershell
python -m pip install -r requirements-decoder.txt
python -m pip install "pyinstaller>=6,<7"
pyinstaller --noconfirm --clean packaging/vdcode-codec.spec
.\dist\vdcode-codec\vdcode-codec.exe --help
```

The spec uses PyInstaller one-folder mode and bundles OpenCV, NumPy, Pillow, and the repository's M001 modules. The end-user does not need a system Python installation.

## CI

The [Windows x64 study](../.github/workflows/vdcode-windows-codec.yml) builds both tools. The job summary lists the compressed size, unpacked file bytes and file count for each standalone ZIP and the combined ZIP. The 14-day Actions artifact includes all three ZIPs and build records. The Godot owner preview has a separate build.

Before upload, [the checker](verify_windows_archives.py) compares the source commit, ZIP sizes and SHA-256 values, and every archived file against the build inventory. The inventory includes hidden files so that an omitted file fails the study. The overlap row counts files shared by both tools at the same relative path, size and SHA-256. It measures uncompressed bytes per copy. Actual disk allocation and savings from packaging changes require separate measurements.

To recheck an extracted Actions artifact, keep all three ZIPs beside `BUILD-MANIFEST.json`. Run the commands below from a checkout of the exact PR head, with the artifact contents in `dist`.

```powershell
python -B packaging/test_windows_archives.py -v
python -B packaging/verify_windows_archives.py dist/BUILD-MANIFEST.json --commit (git rev-parse HEAD)
```

## Limitations

The study resolves dependencies during the build. It covers packaging and codec smoke tests. Signing, clean-machine acceptance, antivirus reputation, startup time and memory use require separate validation.
