"""Offline VDCode M001 revision 0 CLI; reuses repository reference algorithms."""
import argparse, hashlib, json, os, sys
from pathlib import Path
os.environ.setdefault("OPENCV_IO_MAX_IMAGE_PIXELS", "16000000")
sys.path.insert(0, str(Path(__file__).resolve().parent / "research" / "A0"))
import cv2
import numpy as np
import experiment as E

def decode_image(path):
    path = Path(path)
    if path.stat().st_size > 16000000:
        raise ValueError("image file too large")
    im = cv2.imdecode(np.frombuffer(path.read_bytes(), np.uint8), cv2.IMREAD_GRAYSCALE)
    if im is None or im.size > 16000000:
        raise ValueError("invalid or oversized raster image")
    try:
        return E.read(im)
    except ValueError:
        # A self-describing card uses the same square symbol, centered horizontally.
        h, w = im.shape
        if h == w * 5 // 4 and w % 10 == 0:
            s = w * 8 // 10
            return E.read(im[w//5:w//5+s, w//10:w//10+s])
        raise

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("image")
    p.add_argument("--output", help="write exact recovered bytes to a new file")
    a = p.parse_args()
    try:
        d = decode_image(a.image)
        if a.output:
            with open(a.output, "xb") as f:
                f.write(d)
        try:
            t = d.decode("utf-8")
        except UnicodeDecodeError:
            t = None
        print(json.dumps({"status":"verified","bytes":len(d),"sha256":hashlib.sha256(d).hexdigest(),"text":t,"payload_hex":d.hex()}, ensure_ascii=True))
    except (ValueError, OSError, cv2.error) as ex:
        print(json.dumps({"status":"failure","reason":str(ex)}), file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
