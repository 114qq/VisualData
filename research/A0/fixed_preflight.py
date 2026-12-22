"""Fixed-point sparse header sampler matching OpenCV's 5-bit remap grid."""
import cv2 as cv
import numpy as np
from header_preflight import coordinates


def fixed_bits(im, H, g, rot):
    if (not isinstance(im, np.ndarray) or im.dtype != np.uint8 or im.ndim != 3
            or im.shape[2] != 3 or not im.shape[0] or not im.shape[1]
            or max(im.shape[:2]) > 32767):
        raise ValueError("image")
    if g not in (64, 96, 128, 192) or rot not in (0, 1, 2, 3):
        raise ValueError("grid or rotation")
    H = np.asarray(H, dtype=np.float64)
    if H.shape != (3, 3) or not np.isfinite(H).all():
        raise ValueError("homography")
    ok, inv = cv.invert(H)
    if not ok or not np.isfinite(inv).all():
        raise ValueError("singular homography")

    x, y = coordinates(g, rot)
    den = inv[2, 0] * x + inv[2, 1] * y + inv[2, 2]
    if not np.isfinite(den).all() or np.any(np.abs(den) < 1e-12):
        raise ValueError("homography horizon")
    mx = (inv[0, 0] * x + inv[0, 1] * y + inv[0, 2]) / den
    my = (inv[1, 0] * x + inv[1, 1] * y + inv[1, 2]) / den
    qx = np.rint(mx * 32.0)
    qy = np.rint(my * 32.0)
    lo, hi = -32768 * 32, 32767 * 32 + 31
    if (not np.isfinite(qx).all() or not np.isfinite(qy).all()
            or np.any(qx < lo) or np.any(qx > hi)
            or np.any(qy < lo) or np.any(qy > hi)):
        raise ValueError("fixed-point coordinate range")
    qx = qx.astype(np.int64)
    qy = qy.astype(np.int64)
    xy = np.stack((qx >> 5, qy >> 5), axis=-1).astype(np.int16)
    frac = (((qy & 31) << 5) | (qx & 31)).astype(np.uint16)
    sampled = cv.remap(im, xy, frac, cv.INTER_LINEAR,
                       borderMode=cv.BORDER_CONSTANT, borderValue=(255, 255, 255))
    return sampled.mean(1).mean(1) > 127
