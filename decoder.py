"""Offline VDCode M001 revision 0 CLI; reuses repository reference algorithms."""
import argparse, hashlib, json, os, sys
from pathlib import Path
os.environ.setdefault("OPENCV_IO_MAX_IMAGE_PIXELS", "16000000")
sys.path.insert(0, str(Path(__file__).resolve().parent / "research" / "A0"))
import cv2
import numpy as np
import experiment as E

def load_raster(path):
    path = Path(path)
    with path.open("rb") as source:
        contents = source.read(16_000_001)
    if len(contents) > 16_000_000:
        raise ValueError("image file too large")
    if not contents:
        raise ValueError("invalid or oversized raster image")
    im = cv2.imdecode(np.frombuffer(contents, np.uint8), cv2.IMREAD_GRAYSCALE)
    if im is None or im.size > 16000000:
        raise ValueError("invalid or oversized raster image")
    return im


def _axis_windows(length, count):
    # Keep the reference sampler's integer rounding, including one-pixel windows.
    indices = np.arange(count)
    starts = ((indices + 0.25) * length / count).astype(np.intp)
    ends = ((indices + 0.75) * length / count).astype(np.intp)
    sizes = np.maximum(ends - starts, 1)
    for size in np.unique(sizes):
        cells = indices[sizes == size]
        yield cells, starts[cells, None] + np.arange(size)


def sample_grid(image, grid):
    """Batch equal-sized patches while preserving E.sample's exact median rules."""
    count = grid + 8
    height, width = image.shape
    samples = np.empty((count, count), dtype=np.int8)
    columns = list(_axis_windows(width, count))
    for rows, y in _axis_windows(height, count):
        for cols, x in columns:
            patches = image[y[:, None, :, None], x[None, :, None, :]]
            median = np.median(patches, axis=(2, 3), overwrite_input=True)
            samples[np.ix_(rows, cols)] = np.where(median < 96, 0, np.where(median > 159, 1, -1))
    return samples


def _read_region(image, x, y, inspection):
    height, width = image.shape
    matches = []
    for grid in (64, 96, 128, 192):
        if min(height, width) < grid + 8:
            continue
        sampled = sample_grid(image, grid)
        for turns in range(4):
            inspection["trials"] += 1
            try:
                payload = E.decode(np.rot90(sampled, turns))
            except ValueError:
                continue
            matches.append((payload, grid, turns))
    if len(matches) != 1:
        raise ValueError("no unique valid grid")
    payload, grid, turns = matches[0]
    inspection.update(grid=grid, rotation_ccw=90 * turns, region=[x, y, width, height])
    return payload


def decode_raster(im, inspection):
    height, width = im.shape
    inspection.clear()
    inspection.update(width=width, height=height, trials=0)
    try:
        return _read_region(im, 0, 0, inspection)
    except ValueError:
        # A self-describing card uses the same square symbol, centered horizontally.
        if height == width * 5 // 4 and width % 10 == 0:
            side = width * 8 // 10
            x, y = width // 10, width // 5
            return _read_region(im[y:y + side, x:x + side], x, y, inspection)
        raise


def decode_image(path):
    return decode_raster(load_raster(path), {})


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
