"""Narrow Windows packaging rule for the PNG-only vdcode-codec helper."""
from hashlib import sha256
from pathlib import Path
import sys
import warnings

# #110 compared this exact DLL present vs absent in the #106 codec.
PLUGIN = "cv2/opencv_videoio_ffmpeg510_64.dll"
PLUGIN_SHA256 = "939bb62c07dd6884fef14d31bd423aee1be8f6a08cac599593b73540b8e3c326"


def png_entries(entries):
    """Filter the final PyInstaller table after all OpenCV hooks have run."""
    if sys.platform != "win32":
        return entries
    keep = []
    for entry in entries:
        dest, source, kind = entry
        if dest.replace("\\", "/").casefold() == PLUGIN and kind in ("BINARY", "DATA"):
            if sha256(Path(source).read_bytes()).hexdigest() == PLUGIN_SHA256:
                print(f"PNG codec: omit verified video plugin {dest}")
                continue
            warnings.warn(f"Keeping unreviewed video plugin {dest}. Repeat the PNG tests before omitting it.")
        keep.append(entry)
    return keep
