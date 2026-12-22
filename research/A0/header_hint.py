"""Conservative header hint: positive hints only, never a rejection gate."""
import struct
import numpy as np
import verify as V
from fixed_preflight import fixed_bits


def _valid_header(sampled, g):
    if np.asarray(sampled).shape != (336,):
        return False, "sample-count"
    votes = (np.asarray(sampled, dtype=np.uint8).reshape(3, 112).sum(0) >= 2).astype(np.uint8)
    raw = np.packbits(votes).tobytes()
    try:
        magic, revision, method, grid, bits, profile, length, checksum = struct.unpack(">HBBHBBIH", raw)
    except struct.error:
        return False, "header-size"
    if (magic, revision, grid) != (0x5644, 0, g):
        return False, "identity"
    if V.crc(raw[:12]) != checksum:
        return False, "crc"
    if (method, bits) == (1, 1) and profile in (1, 3):
        blocks = V.params(g, profile)[0]
    elif (method, bits, profile) == (32, 5, 1) and g in (96, 192):
        blocks = ((g - 16) ** 2 * 5) // 2040
    else:
        return False, "unsupported-format"
    if length > 223 * blocks - 32:
        return False, "length"
    return True, "valid"


def inspect_header(im, H, g):
    """Return VALID only for a CRC-valid supported header; otherwise UNCERTAIN.

    A negative/uncertain sample is never grounds to skip the full warp decoder.
    """
    for rot in range(4):
        try:
            sampled = fixed_bits(im, H, g, rot)
            ok, reason = _valid_header(sampled, g)
            if ok:
                return {"status": "VALID", "rotation": rot, "reason": reason}
        except Exception:
            # Sampling/geometry uncertainty must fall back to the full warp.
            pass
    return {"status": "UNCERTAIN", "rotation": None, "reason": "no-positive-header"}

