import tempfile
from pathlib import Path

from decoder import decode_image
from make_vdcode import make_card


def main():
    samples = [
        b"",
        b"  leading and trailing spaces  ",
        b"line1\r\nline2\n\n",
        b"\xef\xbb\xbf" + "带 BOM 的提示词".encode("utf-8"),
        "中文提示词".encode("utf-8"),
        "emoji 🚀 and combining e\u0301".encode("utf-8"),
        b"## Markdown\n```python\nprint('hello')\n```",
    ]
    with tempfile.TemporaryDirectory() as directory:
        for index, payload in enumerate(samples):
            image = Path(directory) / f"{index}.png"
            make_card(payload, image)
            assert decode_image(image) == payload, f"round trip mismatch for sample {index}"
        too_large = b"x" * 3314
        try:
            make_card(too_large, Path(directory) / "oversize.png")
        except ValueError:
            pass
        else:
            raise AssertionError("oversize payload accepted")
    print("prompt byte-preservation tests passed, including UTF-8 BOM")


if __name__ == "__main__":
    main()
