import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
BRIDGE = ROOT / "vdcode_codec_bridge.py"


def call(command, cwd, *args):
    p = subprocess.run(
        [*command, *map(str, args)],
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=60,
    )
    raw = p.stdout if p.returncode == 0 else p.stderr
    return p.returncode, json.loads(raw)


def check_truncated_png(command, cwd, root, image):
    # A real PNG cut inside IHDR can make OpenCV print diagnostics before
    # the bridge's JSON. Godot parses the entire failure stream.
    damaged = root / "truncated.png"
    damaged.write_bytes(image.read_bytes()[:24])
    recovered = root / "unexpected.bin"
    raster = root / "unexpected.gray"
    for extra in ([], ["--inspect-raster", str(raster)]):
        job = subprocess.run(
            [*command, "decode", "--image", str(damaged), "--output", str(recovered), *extra],
            cwd=cwd, capture_output=True, timeout=60, env=dict(os.environ, OPENCV_LOG_LEVEL="INFO"),
        )
        assert job.returncode == 1 and not job.stdout, (job.returncode, job.stdout)
        assert not recovered.exists() and not raster.exists()
        reply = json.loads(job.stderr.decode("utf-8"))
        assert reply["status"] == "failure" and reply["reason"], reply
    print("Truncated PNG: one JSON failure and no output in decode and inspect modes PASS")


def check_saved_bytes(command, cwd, root):
    payloads = (b"publisher A\r\n", b"\xff\x00publisher B")
    sources = (root / "publisher-a.bin", root / "publisher-b.bin")
    for source, payload in zip(sources, payloads):
        source.write_bytes(payload)

    target = root / "shared.bin"
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [
            pool.submit(call, command, cwd, "save-bytes", "--input", source, "--output", target)
            for source in sources
        ]
        outcomes = [job.result() for job in jobs]
    assert sorted(code for code, _ in outcomes) == [0, 1], outcomes
    winner = next(index for index, (code, _) in enumerate(outcomes) if code == 0)
    assert outcomes[winner][1]["status"] == "verified", outcomes
    assert outcomes[1 - winner][1]["code"] == "output_exists", outcomes
    assert target.read_bytes() == payloads[winner]
    assert not list(root.glob(".vdcode-*"))
    print("Concurrent file export: one winner, exact bytes and no staging leftovers PASS")

    empty_output = root / "saved-empty.bin"
    code, result = call(command, cwd, "save-bytes", "--input", root / "in-0.bin", "--output", empty_output)
    assert code == 0 and result["output_bytes"] == 0 and empty_output.read_bytes() == b"", result
    print("Empty recovered file export: PASS")

    preview = root / "card-1.png"
    saved = root / "saved-preview.png"
    code, result = call(command, cwd, "save-png", "--input", preview, "--output", saved)
    assert code == 0 and saved.read_bytes() == preview.read_bytes(), result
    code, result = call(command, cwd, "save-png", "--input", preview, "--output", saved)
    assert code == 1 and result["code"] == "output_exists" and saved.read_bytes() == preview.read_bytes(), result
    assert not list(root.glob(".vdcode-*"))
    print("Preview PNG byte fidelity and existing destination refusal: PASS")


def check_read_inspection(command, cwd, root):
    image = root / "card-1.png"
    raster = root / "sampler.l8"
    output = root / "inspected.bin"
    code, result = call(command, cwd, "decode", "--image", image, "--output", output, "--inspect-raster", raster)
    assert code == 0 and output.read_bytes() == (root / "in-1.bin").read_bytes(), result
    assert result["inspection"] == dict(width=720, height=900, grid=64, rotation_ccw=0,
                                        region=[72, 144, 576, 576], trials=32)
    assert raster.stat().st_size == 720 * 900
    code, result = call(command, cwd, "decode", "--image", image, "--output", root / "other.bin",
                        "--inspect-raster", raster)
    assert code == 1 and result["code"] == "output_exists" and not (root / "other.bin").exists()
    print("Inspect: exact output, sampler input, verified region and refusal to replace a raster PASS")


def check_png_transport(command, cwd, root):
    """Compare the decoder's actual input raster independently of PNG bytes."""
    from PIL import Image

    original = root / "card-1.png"
    expected = (root / "in-1.bin").read_bytes()
    raster = (root / "sampler.l8").read_bytes()
    with Image.open(original) as image:
        assert image.mode == "L" and image.tobytes() == raster
        for level in (0, 9):
            received = root / f"attachment-{level}.png"
            image.save(received, compress_level=level)
            output = root / f"attachment-{level}.bin"
            inspected = root / f"attachment-{level}.l8"
            code, result = call(command, cwd, "decode", "--image", received,
                                "--output", output, "--inspect-raster", inspected)
            assert code == 0 and result["status"] == "verified", result
            assert inspected.read_bytes() == raster and output.read_bytes() == expected
            same_file = original.read_bytes() == received.read_bytes()
            if level == 0:
                assert not same_file, "expected a distinct uncompressed PNG stream"
            print(f"PNG level={level} file_equal={same_file} raster_equal=True payload_equal=True "
                  f"png_sha256={hashlib.sha256(received.read_bytes()).hexdigest()} "
                  f"raster_sha256={hashlib.sha256(raster).hexdigest()}")
    print("Original PNG and two lossless rewrites recovered the same bytes: PASS")


def check_incomplete_write_cleanup(root):
    from vdcode_codec_bridge import _publish_new_output

    destination = root / "partial.bin"

    def fail_after_write(staged):
        staged.write_bytes(b"partial")
        assert not destination.exists()
        raise OSError("simulated write failure")

    try:
        _publish_new_output(destination, fail_after_write)
    except OSError as exc:
        assert str(exc) == "simulated write failure", exc
    else:
        raise AssertionError("write failure was suppressed")
    assert not destination.exists() and not list(root.glob(".vdcode-*"))
    print("Incomplete stage is invisible and is cleaned after write failure: PASS")


def check_failed_card_verification(root):
    from make_vdcode import make_card
    from vdcode_codec_bridge import encode

    source = root / "verify-source.bin"
    source.write_bytes(b"first")
    destination = root / "rejected.png"

    def wrong_payload(raw, staged):
        make_card(b"other", staged)

    def invalid_image(raw, staged):
        staged.write_bytes(b"not a PNG")

    for render in (wrong_payload, invalid_image):
        with patch("make_vdcode.make_card", side_effect=render):
            try:
                encode(source, destination)
            except ValueError:
                pass
            else:
                raise AssertionError(f"{render.__name__} passed verification")
        assert not destination.exists() and not list(root.glob(".vdcode-*"))
        print(f"Failed card verification ({render.__name__}) leaves no output or temporary stage: PASS")


def check_unavailable_codec(root):
    # Exercise a fresh interpreter so the real libraries cannot be cached.
    # The fake modules deliberately print diagnostics before failing.
    fixture = root / "unavailable"
    fixture.mkdir()
    script = fixture / BRIDGE.name
    script.write_bytes(BRIDGE.read_bytes())
    source, target, raster = fixture / "raw", fixture / "out", fixture / "inspect"
    source.write_bytes(b"valid input")
    noisy = "import sys\nprint('setup hint')\nprint('private detail', file=sys.stderr)\n"
    decoder = fixture / "decoder.py"
    make_card = fixture / "make_vdcode.py"
    for error, operations in (("ImportError", ["encode", "decode", "inspect"]),
                              ("OSError", ["encode", "decode", "inspect"]),
                              ("Pillow", ["encode"])):
        if error == "Pillow":
            decoder.write_text("cv2 = decode_image = None\n", encoding="utf-8")
            make_card.write_text(noisy + "raise ImportError('PIL')\n", encoding="utf-8")
        else:
            decoder.write_text(noisy + f"raise {error}('private path')\n", encoding="utf-8")
        for operation in operations:
            args = ["encode", "--input"] if operation == "encode" else ["decode", "--image"]
            extra = ["--inspect-raster", raster] if operation == "inspect" else []
            job = subprocess.run([sys.executable, "-B", "-E", "-S", script, *args, source,
                                  "--output", target, *extra], cwd=fixture, capture_output=True, timeout=15)
            assert job.returncode == 1 and not job.stdout and len(job.stderr.splitlines()) == 1, (error, operation)
            assert json.loads(job.stderr) == {
                "status": "failure", "code": "codec_unavailable",
                "reason": "VDCode could not load its image libraries. Extract the full package again or reinstall VDCode.",
            }
            assert not target.exists() and not raster.exists() and not list(fixture.glob(".vdcode-*"))
            print("Image library unavailable:", error, operation, "PASS")


def check_native_encode_errors(root):
    from io import StringIO
    from decoder import cv2
    import vdcode_codec_bridge as bridge

    source, target = root / "native.bin", root / "native.png"
    source.write_bytes(b"sample")
    args = [str(BRIDGE), "encode", "--input", str(source), "--output", str(target)]
    for operation in ("make_vdcode.make_card", "decoder.decode_image"):
        diagnostic = StringIO()
        with patch.object(sys, "argv", args), patch.object(sys, "stderr", diagnostic), \
             patch.dict(os.environ), patch(operation, side_effect=cv2.error("synthetic native error")):
            assert bridge.main() == 1
        assert json.loads(diagnostic.getvalue()) == {"status": "failure", "reason": "synthetic native error"}
        assert not target.exists() and not list(root.glob(".vdcode-*"))
        print(f"Native failure in {operation} returns one JSON error without staged files: PASS")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--codec-exe", type=Path, help="test the built standalone codec instead of source")
    args = parser.parse_args()
    command = [str(args.codec_exe.resolve())] if args.codec_exe else [sys.executable, str(BRIDGE)]
    cwd = args.codec_exe.resolve().parent if args.codec_exe else ROOT
    help_result = subprocess.run([*command, "--help"], cwd=cwd, capture_output=True, text=True)
    assert help_result.returncode == 0, help_result.stderr
    print("--help: PASS")
    samples = [
        b"",
        b" leading/trailing ",
        b"line1\r\nline2\n\n",
        "中文提示词".encode("utf-8"),
        b"\xef\xbb\xbfBOM",
        "emoji 🚀 and combining e\u0301".encode("utf-8"),
        b"\x00\xff\x80\x00",
        bytes(i % 256 for i in range(3313)),
    ]
    with tempfile.TemporaryDirectory(prefix="VDCode space \u4e2d\u6587 ") as directory:
        root = Path(directory)
        for index, data in enumerate(samples):
            source = root / f"in-{index}.bin"
            image = root / f"card-{index}.png"
            recovered = root / f"out-{index}.bin"
            source.write_bytes(data)
            code, result = call(command, cwd, "encode", "--input", source, "--output", image)
            assert code == 0 and result["status"] == "verified", result
            assert result["input_bytes"] == len(data) and result["output_bytes"] == image.stat().st_size
            assert result["verified_sha256"] == result["input_sha256"] == hashlib.sha256(data).hexdigest(), result
            assert result["output_sha256"] == hashlib.sha256(image.read_bytes()).hexdigest(), result
            code, result = call(command, cwd, "decode", "--image", image, "--output", recovered)
            assert code == 0 and result["status"] == "verified", result
            assert recovered.read_bytes() == data, f"byte mismatch for fixture {index}"
            assert result["output_sha256"] == hashlib.sha256(data).hexdigest()
            image_bytes = image.read_bytes()
            code, result = call(command, cwd, "encode", "--input", source, "--output", image)
            assert code == 1 and result["code"] == "output_exists", result
            assert image.read_bytes() == image_bytes
            code, result = call(command, cwd, "decode", "--image", image, "--output", recovered)
            assert code == 1 and result["code"] == "output_exists", result
            assert recovered.read_bytes() == data
            print(f"fixture {index}: {len(data)} bytes, sha256={hashlib.sha256(data).hexdigest()}, exact roundtrip + both overwrite refusals PASS")
        check_truncated_png(command, cwd, root, root / "card-0.png")
        oversized = root / "oversized.bin"
        oversized.write_bytes(b"x" * 3314)
        code, result = call(command, cwd, "encode", "--input", oversized, "--output", root / "oversized.png")
        assert code != 0 and result["status"] == "failure", "oversized input was accepted"
        assert not (root / "oversized.png").exists()
        print("3314-byte oversized input refusal: PASS")
        check_saved_bytes(command, cwd, root)
        check_read_inspection(command, cwd, root)
        if not args.codec_exe:
            check_png_transport(command, cwd, root)
            check_incomplete_write_cleanup(root)
            check_failed_card_verification(root)
            check_native_encode_errors(root)
            check_unavailable_codec(root)
    print("codec bridge byte-exact and refusal tests passed")


if __name__ == "__main__":
    main()
