"""Prepare a local-only #105 owner trial using two hash-pinned Windows preview codecs."""
import argparse
import base64
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


# Pinned owner SHA256SUMS covers the codec and all its shipped dependencies.
INDEX = {
    "8eb563ed7c25863f60308fb816634cf9015d2405": "0a8f81e7f3590933d699ff681f4d2cc37511ea1aa394f7ad4cfddcd9ebb67516",
    "572d440d0386bc757165c4d3333b7e8793007f3f": "cd6b8a0918041bd73d2454efbc1b2520f36e4a1c0aedcefe0ef1eaf13ed9b81e",
    "e5cb6f949c5e613d8a5f726d449870b12d1900fe": "dab2c93ab57f346281a0886bb052799e907eb73d8c75931f2d34d5d5fd32315f",
    "33f3fb9a4d0101f2967e216c4135500b46ddba51": "d732b7cef5e9d8b408bb40d77f74682ba5bc441904bd2c3ea3ad329a87b07ab8",
}
COMBINED = "33f3fb9a4d0101f2967e216c4135500b46ddba51"
PAIRS = {
    "8eb563ed7c25863f60308fb816634cf9015d2405": "572d440d0386bc757165c4d3333b7e8793007f3f",
    "e5cb6f949c5e613d8a5f726d449870b12d1900fe": COMBINED,
}
NEGATIVE = {
    "unsupported.png": "80beec2527b1900d0f5fa99f96f955bacef24933934b74d50cbb9a0aadb455ea",
    "damaged.png": "796881d1463cc8e688a9aaefc7b679f3492ad6754beb15bcc70041a3febb0b47",
}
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


def verify_samples(folder):
    expected = Path(__file__).with_name("evidence") / "combined" / "sample-checksums.txt"
    check((folder / "SHA256SUMS").read_bytes() == expected.read_bytes(), "Unexpected kit index")
    for line in expected.read_text(encoding="utf8").splitlines():
        path = folder / line[66:]
        check(path.parent == folder and digest(path.read_bytes()) == line[:64], "Unexpected sample " + path.name)


def codec(root):
    source = (root / "Windows/SOURCE_COMMIT.txt").read_text().strip()
    index = (root / "SHA256SUMS").read_bytes()
    check(INDEX.get(source) == digest(index), "Wrong owner build or checksum index")
    rows = {line[66:]: line[:64] for line in index.decode().splitlines() if line[66:].startswith("Windows/")}
    actual = {p.relative_to(root).as_posix() for p in (root / "Windows").rglob("*") if p.is_file()}
    check(actual == rows.keys(), "Unexpected Windows file set")
    for name, sha in rows.items():
        check(digest((root / name).read_bytes()) == sha, "Windows file mismatch " + name)
    print("Verified", source, len(rows), "Windows files", flush=True)
    return root / "Windows/codec/vdcode-codec.exe", source


def run(build, operation, path, destination, reject=False):
    exe, source = build
    flag = "--image" if operation == "decode" else "--input"
    check(not destination.exists(), "Expected a fresh output")
    # Only historical builds predate #115. Exercise #116 with the inherited environment.
    env = None if source == COMBINED else dict(os.environ, OPENCV_LOG_LEVEL="SILENT")
    job = subprocess.run([exe, operation, flag, path, "--output", destination],
                         capture_output=True, timeout=45, cwd=exe.parent, env=env)
    reply = json.loads(job.stderr if job.returncode else job.stdout)
    if reject:
        check(job.returncode != 0 and not job.stdout and reply["status"] == "failure" and not destination.exists(),
              f"Unexpected output for {path.name}")
    else:
        check(job.returncode == 0 and reply["status"] == "verified" and destination.is_file(),
              f"Unexpected codec status for {path.name}")


def prepare(base, candidate, output):
    check(not output.exists() and output.parent.is_dir(), "Select a new output in an existing directory")
    reference, trial = codec(base), codec(candidate)
    check(PAIRS.get(reference[1]) == trial[1], "Use either #114 with #116 or #106 with #111")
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
        invalid = [truncated]
        for filename, sha in NEGATIVE.items():
            raw = (Path(__file__).with_name("fixtures") / filename).read_bytes()
            check(digest(raw) == sha, "Unexpected fixture " + filename)
            image = result / filename
            image.write_bytes(raw)
            invalid.append(image)
        for key, build in (("baseline", reference), ("candidate", trial)):
            run(build, "encode", too_big, root / (key + "-oversize.png"), reject=True)
            for bad in invalid:
                run(build, "decode", bad, root / (key + "-" + bad.stem + ".bin"), reject=True)
            print("REJECT no output", key, "3314 bytes and", *(bad.name for bad in invalid), flush=True)
        template = Path(__file__).with_name("trial.html").read_text(encoding="utf8")
        check(template.count("__SAMPLES__") == 1, "Expected one fixture placeholder")
        samples = dict(cards=cards, rejects={p.name: base64.b64encode(p.read_bytes()).decode("ascii")
                                             for p in (too_big, *invalid)})
        html = template.replace("__SAMPLES__", json.dumps(samples, ensure_ascii=False).replace("<", "\\u003c"))
        (result / "index.html").write_text(html, encoding="utf8", newline="\n")
        sums = [f"{digest(f.read_bytes())}  {f.name}\n" for f in sorted(result.iterdir())]
        (result / "SHA256SUMS").write_text("".join(sums), encoding="utf8", newline="\n")
        verify_samples(result)
        result.rename(output)
    print("Prepared", len(cards), "pairs,", len(samples["rejects"]), "rejection samples, index and checksums")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("baseline", "candidate", "output"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    prepare(args.baseline.resolve(), args.candidate.resolve(), args.output.resolve())
