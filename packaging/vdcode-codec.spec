# PyInstaller one-folder build for the standalone M001 codec helper.
from pathlib import Path
import sys
from PyInstaller.utils.hooks import collect_all

ROOT = Path(SPECPATH).resolve().parent
datas = []
binaries = []
hiddenimports = ["experiment", "verify", "check"]
for package in ("cv2", "numpy", "PIL"):
    package_datas, package_binaries, package_hidden = collect_all(package)
    datas += package_datas
    binaries += package_binaries
    hiddenimports += package_hidden

a = Analysis(
    [str(ROOT / "vdcode_codec_bridge.py")],
    pathex=[str(ROOT), str(ROOT / "research" / "A0")],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter", "matplotlib", "pytest", "jupyter"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="vdcode-codec",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,
)
# Limit the change to this helper's output. Other specs retain their own tables.
sys.path.insert(0, SPECPATH)
from vdcode_png_bundle import png_entries

coll = COLLECT(
    exe,
    png_entries(a.binaries),
    png_entries(a.datas),
    strip=False,
    upx=False,
    name="vdcode-codec",
)
