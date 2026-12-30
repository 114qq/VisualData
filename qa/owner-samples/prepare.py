"""Prepare a local-only #105 owner trial using two hash-pinned Windows preview codecs."""
import argparse
import base64
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


BASE = ("8eb563ed7c25863f60308fb816634cf9015d2405",
        "b6666a0b3847f87c9fbf8ab94e7bcaeca111c4483904704ab77fca3ef425d963")
CANDIDATE = ("572d440d0386bc757165c4d3333b7e8793007f3f",
             "9a56f79d4cebf45036fca0d7086bf430509f3b256cd70cadc0c8032680bfe03b")
HELLO = "a522222ae494ef792f40584657d82544e8894adb5d44abfc045d9388e0113b4a"
FIXTURES = (
    ("hello.txt", "Hello, VDCode!", b"Hello, VDCode!"),
    ("languages.txt", "中文 · 日本語 · English", "你好，世界！\nこんにちは、世界！\nHello, world!".encode("utf-8")),
    ("line-breaks.txt", "BOM 与混合换行", b"\xef\xbb\xbfline 1\r\nline 2\nlast\r\n"),
    ("binary.bin", "含零字节的二进制", bytes.fromhex("00 ff 80 0d 0a 41 00")),
    ("empty.bin", "空文件", b""),
    ("one.bin", "单个零字节", b"\0"),
    ("limit.bin", "单张容量上限", bytes((i * 37 + 11) % 256 for i in range(3313))),
)


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(data):
    return sha256(data).hexdigest()


def codec(root, pin):
    path = root / "Windows/codec/vdcode-codec.exe"
    check((root / "Windows/SOURCE_COMMIT.txt").read_text().strip() == pin[0], "Wrong Windows build")
    check(digest(path.read_bytes()) == pin[1], "Wrong codec")
    return path


def run(exe, operation, path, destination, reject=False):
    flag = "--image" if operation == "decode" else "--input"
    check(not destination.exists(), "Expected a fresh output")
    # The two pinned previews predate #115. Keep native diagnostics out of
    # their JSON channel without changing either installation or our parent.
    job = subprocess.run([exe, operation, flag, path, "--output", destination],
                         capture_output=True, timeout=45, cwd=exe.parent,
                         env=dict(os.environ, OPENCV_LOG_LEVEL="SILENT"))
    reply = json.loads(job.stderr if job.returncode else job.stdout)
    if reject:
        check(job.returncode != 0 and reply["status"] == "failure" and not destination.exists(),
              f"Unexpected output for {path.name}")
    else:
        check(job.returncode == 0 and reply["status"] == "verified" and destination.is_file(),
              f"Unexpected codec status for {path.name}")


def prepare(base, candidate, output):
    check(not output.exists() and output.parent.is_dir(), "Select a new output in an existing directory")
    reference, trial = codec(base, BASE), codec(candidate, CANDIDATE)
    hello = (candidate / "Guide/assets/hello.png").read_bytes()
    check(digest(hello) == HELLO, "Guide sample differs from the reviewed PNG")
    cards = []
    with TemporaryDirectory(dir=output.parent, prefix="vd105-") as folder:
        root = Path(folder)
        result = root / "samples"
        result.mkdir()
        for name, label, raw in FIXTURES:
            source = result / name
            image = source.with_suffix(".png")
            source.write_bytes(raw)
            run(trial, "encode", source, image)
            other = root / image.name
            run(reference, "encode", source, other)
            for reader, card, tag in ((reference, image, "baseline"), (trial, other, "candidate")):
                restored = root / (tag + "-" + name)
                run(reader, "decode", card, restored)
                check(restored.read_bytes() == raw, "Restoration mismatch " + name)
            if name == "hello.txt":
                (root / "guide.png").write_bytes(hello)
                run(trial, "decode", root / "guide.png", root / "guide.bin")
                check((root / "guide.bin").read_bytes() == raw, "Guide text mismatch")
            cards.append(dict(file=name, png=image.name, label=label, bytes=len(raw), sha256=digest(raw),
                              image=base64.b64encode(image.read_bytes()).decode("ascii"),
                              data=base64.b64encode(raw).decode("ascii")))
            print("EXACT both directions", name, len(raw), digest(raw), flush=True)
        too_big = result / "oversize-3314.bin"
        too_big.write_bytes(FIXTURES[-1][-1] + b"!")
        truncated = result / "truncated.png"
        truncated.write_bytes((result / "hello.png").read_bytes()[:24])
        for key, exe in (("baseline", reference), ("candidate", trial)):
            run(exe, "encode", too_big, root / (key + "-oversize.png"), reject=True)
            run(exe, "decode", truncated, root / (key + "-damaged.bin"), reject=True)
            print("REJECT no output", key, "3314 bytes and truncated PNG", flush=True)
        template = Path(__file__).with_name("trial.html").read_text(encoding="utf8")
        check(template.count("__SAMPLES__") == 1, "Expected one fixture placeholder")
        samples = dict(cards=cards, rejects={p.name: base64.b64encode(p.read_bytes()).decode("ascii")
                                             for p in (too_big, truncated)})
        html = template.replace("__SAMPLES__", json.dumps(samples, ensure_ascii=False).replace("<", "\\u003c"))
        (result / "index.html").write_text(html, encoding="utf8", newline="\n")
        sums = [f"{digest(f.read_bytes())}  {f.name}\n" for f in sorted(result.iterdir())]
        (result / "SHA256SUMS").write_text("".join(sums), encoding="utf8", newline="\n")
        result.rename(output)
    print("Prepared", len(cards), "pairs, 2 rejection samples, index and checksums")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("baseline", "candidate", "output"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    prepare(args.baseline.resolve(), args.candidate.resolve(), args.output.resolve())
