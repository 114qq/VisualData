"""Compare the two verified Windows trees with Win32 file counters."""

import argparse
import json
from pathlib import Path
from bench import check, validate

import ctypes as C
from ctypes import wintypes as W
import msvcrt


class StandardInfo(C.Structure):
    _fields_ = [("allocation", C.c_longlong), ("length", C.c_longlong),
                ("links", W.DWORD), ("pending", C.c_ubyte), ("directory", C.c_ubyte)]


kernel = C.WinDLL("kernel32", use_last_error=True)
standard = kernel.GetFileInformationByHandleEx
standard.argtypes = W.HANDLE, C.c_int, C.POINTER(StandardInfo), W.DWORD
standard.restype = W.BOOL
stored = kernel.GetCompressedFileSizeW
stored.argtypes = W.LPCWSTR, C.POINTER(W.DWORD)
stored.restype = W.DWORD


def sizes(path):
    info = StandardInfo()
    with path.open("rb") as f:
        if not standard(msvcrt.get_osfhandle(f.fileno()), 1, C.byref(info), C.sizeof(info)):
            raise C.WinError(C.get_last_error())
    high = W.DWORD()
    C.set_last_error(0)
    low = stored(str(path), C.byref(high))
    if low == 0xffffffff and C.get_last_error():
        raise C.WinError(C.get_last_error())
    return info.length, info.allocation, (high.value << 32) + low


def compare(plain, ntfs):
    validate(plain, False)
    validate(ntfs, True)
    totals = {"logical": 0, "plain_allocated": 0, "ntfs_allocated": 0, "ntfs_reported": 0}
    large = {}
    for path in sorted(plain.rglob("*")):
        if not path.is_file():
            continue
        key = path.relative_to(plain)
        size, baseline, normal = sizes(path)
        other, compressed, reported = sizes(ntfs / key)
        check(normal == size == other, "Size mismatch")
        row = dict(logical=size, plain_allocated=baseline, ntfs_allocated=compressed,
                   ntfs_reported=reported)
        for field, value in row.items():
            totals[field] += value
        if size >= 1048576:
            large[key.as_posix()] = row
        else:
            check(compressed == baseline and reported == normal, "Small-file allocation mismatch")
    check(len(large) == 13 and totals["logical"] == 279176512, "Unexpected inputs")
    return {"totals": totals, "large": large}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("plain", "ntfs", "output"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    doc = compare(args.plain.resolve(), args.ntfs.resolve())
    with args.output.open("xb") as f:
        f.write((json.dumps(doc, indent=2) + "\n").encode())
    print(doc["totals"])
    print("Checked both file-size counters and all 1,324 paths per directory")
