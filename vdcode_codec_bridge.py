"""Local file-based bridge between Godot UI and the reference M001 Python codec.

The bridge never evaluates user text as code or shell syntax. All payloads move
through files. Handled commands return one JSON on stdout (success) or stderr (failure).
"""
import argparse
import hashlib
import json
import os
import sys
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

MAX_PAYLOAD_BYTES = 3313
MAX_PREVIEW_PNG_BYTES = 16_000_000


class _ImageLibraryUnavailable(Exception):
    pass


@contextmanager
def _image_imports():
    # This CLI runs one job per process. Some dependencies print installation
    # advice on import failure, which would invalidate the JSON on either pipe.
    with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
        try:
            yield
        except (ImportError, OSError) as exc:
            raise _ImageLibraryUnavailable from exc


def emit(payload, stream=sys.stdout):
    print(json.dumps(payload, ensure_ascii=True), file=stream)


def _publish_new_output(output_path: Path, write_staged):
    # Keep the filename suffix for image format detection, and keep the stage
    # on the destination filesystem so publishing never copies a partial file.
    with TemporaryDirectory(dir=output_path.parent, prefix=".vdcode-") as directory:
        staged = Path(directory) / output_path.name
        write_staged(staged)
        size = staged.stat().st_size
        try:
            if os.name == "nt":
                staged.rename(output_path)
            else:
                os.link(staged, output_path)
        except FileExistsError as exc:
            raise FileExistsError("output already exists; refusing to overwrite") from exc
    return size


def encode(input_path: Path, output_path: Path):
    if output_path.exists():
        raise FileExistsError("output already exists; refusing to overwrite")
    with input_path.open("rb") as source:
        size = os.fstat(source.fileno()).st_size
        if size > MAX_PAYLOAD_BYTES:
            raise ValueError(f"payload is {size} bytes; current M001 source limit is {MAX_PAYLOAD_BYTES}")
        raw = source.read(MAX_PAYLOAD_BYTES + 1)
    if len(raw) != size:
        raise ValueError("source file size changed while reading")

    # Only a valid source needs the image stack. Keep the final no-overwrite
    # check in _publish_new_output for races after this early refusal.
    with _image_imports():
        from decoder import cv2, decode_image
        from make_vdcode import make_card

    recovered = None
    png_digest = None

    def write_verified_card(staged):
        nonlocal recovered, png_digest
        try:
            make_card(raw, staged)
            recovered = decode_image(staged)
        except cv2.error as exc:
            raise ValueError(str(exc)) from exc
        if recovered != raw:
            raise ValueError("generated card failed byte-exact verification")
        png_digest = hashlib.sha256(staged.read_bytes()).hexdigest()

    output_bytes = _publish_new_output(output_path, write_verified_card)
    emit({
        "status": "verified",
        "operation": "encode",
        "input_bytes": len(raw),
        "input_sha256": hashlib.sha256(raw).hexdigest(),
        "verified_sha256": hashlib.sha256(recovered).hexdigest(),
        "output_sha256": png_digest,
        "output_bytes": output_bytes,
    })


def decode(image_path: Path, output_path: Path, inspect_raster=None):
    with _image_imports():
        from decoder import decode_raster, load_raster

    image = load_raster(image_path)
    inspection = {}
    details = {}
    if inspect_raster is not None:
        if inspect_raster.resolve() == output_path.resolve():
            raise ValueError("inspection and output paths must differ")
        _publish_new_output(inspect_raster, lambda staged: staged.write_bytes(image.tobytes()))
        details["inspection"] = inspection
    try:
        raw = decode_raster(image, inspection)
    except ValueError as exc:
        if inspect_raster is None:
            raise
        emit({"status": "failure", "reason": str(exc), **details}, sys.stderr)
        return 1
    _publish_new_output(output_path, lambda staged: staged.write_bytes(raw))
    emit({
        "status": "verified",
        "operation": "decode",
        "output_bytes": len(raw),
        "output_sha256": hashlib.sha256(raw).hexdigest(),
        "utf8": _is_utf8(raw),
        **details,
    })


def save_png(input_path: Path, output_path: Path):
    with input_path.open("rb") as source:
        raw = source.read(MAX_PREVIEW_PNG_BYTES + 1)
    if len(raw) > MAX_PREVIEW_PNG_BYTES or not raw.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("invalid preview PNG")
    size = _publish_new_output(output_path, lambda staged: staged.write_bytes(raw))
    emit({"status": "verified", "operation": "save-png", "output_bytes": size})


def save_bytes(input_path: Path, output_path: Path):
    size = _publish_new_output(output_path, lambda staged: copyfile(input_path, staged))
    emit({"status": "verified", "operation": "save-bytes", "output_bytes": size})


def _is_utf8(raw):
    try:
        raw.decode("utf-8", errors="strict")
        return True
    except UnicodeDecodeError:
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name, handler, input_option in (
        ("encode", encode, "--input"),
        ("decode", decode, "--image"),
        ("save-png", save_png, "--input"),
        ("save-bytes", save_bytes, "--input"),
    ):
        command = sub.add_parser(name)
        command.add_argument(input_option, required=True, type=Path, dest="source")
        command.add_argument("--output", required=True, type=Path)
        if name == "decode":
            command.add_argument("--inspect-raster", type=Path, help="write the grayscale sampler input for inspection")
        command.set_defaults(handler=handler)
    args = parser.parse_args()

    errors = (OSError, ValueError)
    if args.command in ("encode", "decode"):
        # The desktop reads the entire stdout or stderr pipe as one JSON
        # object. Configure this CLI process before OpenCV initializes so
        # native image diagnostics cannot prefix the structured reply.
        os.environ["OPENCV_LOG_LEVEL"] = "SILENT"

    try:
        if args.command == "decode":
            with _image_imports():
                from decoder import cv2
            errors += (cv2.error,)
            return decode(args.source, args.output, args.inspect_raster) or 0
        args.handler(args.source, args.output)
        return 0
    except _ImageLibraryUnavailable:
        emit({"status": "failure", "code": "codec_unavailable",
              "reason": "VDCode could not load its image libraries. Extract the full package again or reinstall VDCode."}, sys.stderr)
        return 1
    except FileExistsError as exc:
        emit({"status": "failure", "code": "output_exists", "reason": str(exc)}, sys.stderr)
        return 1
    except errors as exc:
        emit({"status": "failure", "reason": str(exc)}, sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
