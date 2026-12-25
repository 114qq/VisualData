"""Local file-based bridge between Godot UI and the reference M001 Python codec.

The bridge never evaluates user text as code or shell syntax. All payloads move
through files; stdout contains a small JSON status object.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import cv2

from decoder import decode_image
from make_vdcode import make_card


def emit(payload, stream=sys.stdout):
    print(json.dumps(payload, ensure_ascii=True), file=stream)


def encode(input_path: Path, output_path: Path):
    if output_path.exists():
        raise FileExistsError("output already exists; refusing to overwrite")
    raw = input_path.read_bytes()
    if len(raw) > 3313:
        raise ValueError(f"payload is {len(raw)} bytes; current M001 source limit is 3313")
    # Reserve the destination with exclusive creation so an existing file is
    # never silently replaced by the generator.
    with output_path.open("xb"):
        pass
    try:
        make_card(raw, output_path)
    except Exception:
        output_path.unlink(missing_ok=True)
        raise
    emit({
        "status": "verified",
        "operation": "encode",
        "input_bytes": len(raw),
        "input_sha256": hashlib.sha256(raw).hexdigest(),
        "output_bytes": output_path.stat().st_size,
    })


def decode(image_path: Path, output_path: Path):
    raw = decode_image(image_path)
    with output_path.open("xb") as stream:
        stream.write(raw)
    emit({
        "status": "verified",
        "operation": "decode",
        "output_bytes": len(raw),
        "output_sha256": hashlib.sha256(raw).hexdigest(),
        "utf8": _is_utf8(raw),
    })


def _is_utf8(raw):
    try:
        raw.decode("utf-8", errors="strict")
        return True
    except UnicodeDecodeError:
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    enc = sub.add_parser("encode")
    enc.add_argument("--input", required=True, type=Path)
    enc.add_argument("--output", required=True, type=Path)
    dec = sub.add_parser("decode")
    dec.add_argument("--image", required=True, type=Path)
    dec.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.command == "encode":
            encode(args.input, args.output)
        else:
            decode(args.image, args.output)
        return 0
    except (OSError, ValueError, cv2.error) as exc:
        emit({"status": "failure", "reason": str(exc)}, sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
