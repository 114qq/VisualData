#!/usr/bin/env python3
"""Independent arithmetic spot-check for the M001 rev-0 specification.

This is not a full matrix encoder/decoder and does not test image recovery.
It uses only the Python standard library.
"""
from __future__ import annotations

import json
import math
import struct
import sys


def gf_mul(a: int, b: int) -> int:
    result = 0
    while b:
        if b & 1:
            result ^= a
        a <<= 1
        if a & 0x100:
            a ^= 0x11D
        b >>= 1
    return result


def gf_pow(a: int, exponent: int) -> int:
    result = 1
    for _ in range(exponent):
        result = gf_mul(result, a)
    return result


def poly_mul(a: list[int], b: list[int]) -> list[int]:
    result = [0] * (len(a) + len(b) - 1)
    for i, left in enumerate(a):
        for j, right in enumerate(b):
            result[i + j] ^= gf_mul(left, right)
    return result


def generator_32() -> bytes:
    result = [1]
    for index in range(32):
        result = poly_mul(result, [1, gf_pow(2, index)])
    return bytes(result)


def crc16_ccitt_false(data: bytes) -> int:
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ (0x1021 if crc & 0x8000 else 0)) & 0xFFFF
    return crc


def make_header(grid: int, profile: int, payload_length: int) -> bytes:
    prefix = struct.pack(
        ">HBBHBBI", 0x5644, 0, 1, grid, 1, profile, payload_length
    )
    return prefix + crc16_ccitt_false(prefix).to_bytes(2, "big")


def require(condition: bool, check: str) -> None:
    # A validation run must reject mismatches even with python -O.
    if not condition:
        raise ValueError(f"M001 check failed for {check}")


def capacity_rows() -> list[dict[str, int]]:
    rows = []
    for grid in (64, 96, 128, 192):
        data_cells = (grid - 16) ** 2
        blocks = data_cells // 2040
        encoded_bytes = 255 * blocks
        multiplier = math.isqrt(encoded_bytes - 1) + 1
        while math.gcd(multiplier, encoded_bytes) != 1:
            multiplier += 1
        positions = {
            (multiplier * index) % encoded_bytes
            for index in range(encoded_bytes)
        }
        require(len(positions) == encoded_bytes, f"permutation at grid {grid}")
        rows.append({
            "G": grid,
            "N": grid + 8,
            "data_cells": data_cells,
            "RS_blocks": blocks,
            "encoded_bytes": encoded_bytes,
            "max_payload_bytes": 223 * blocks - 32,
            "unused_data_cells": data_cells - 2040 * blocks,
            "header_slots": 29 * grid - 464,
            "profile3_multiplier": multiplier,
        })
    # Literal values from the draft capacity and profile 3 tables. A formula
    # error must fail the run even when the resulting permutation is bijective.
    columns = ("G", "N", "data_cells", "RS_blocks", "encoded_bytes",
               "max_payload_bytes", "unused_data_cells", "header_slots", "profile3_multiplier")
    expected = [
        (64, 72, 2304, 1, 255, 191, 264, 1392, 16),
        (96, 104, 6400, 3, 765, 637, 280, 2320, 28),
        (128, 136, 12544, 6, 1530, 1306, 304, 3248, 41),
        (192, 200, 30976, 15, 3825, 3313, 376, 5104, 62),
    ]
    require(rows == [dict(zip(columns, values)) for values in expected], "capacity table")
    return rows


def main() -> int:
    require(gf_mul(0x53, 0xCA) == 0x8F, "GF multiplication")
    alpha_cycle = [gf_pow(2, index) for index in range(255)]
    require(len(set(alpha_cycle)) == 255, "alpha cycle")
    require(gf_pow(2, 255) == 1, "alpha order")

    expected_generator = bytes.fromhex(
        "01744034ae367e10c2a221219db0c5e10c3b37fde4942fb3b9188afd148e37ac58"
    )
    actual_generator = generator_32()
    require(actual_generator == expected_generator, "generator polynomial")
    require(crc16_ccitt_false(b"123456789") == 0x29B1, "CRC")

    vectors = [
        (64, 1, 0, "564400010040010100000000a97b"),
        (64, 1, 10, "56440001004001010000000a0831"),
        (96, 3, 10, "56440001006001030000000a2244"),
    ]
    for grid, profile, length, expected_hex in vectors:
        require(
            make_header(grid, profile, length).hex() == expected_hex,
            f"header at grid {grid}, profile {profile}, length {length}",
        )

    result = {
        "status": "PASS",
        "runtime": sys.version.split()[0],
        "gf_example": "53*CA=8F",
        "alpha_order": 255,
        "generator32": actual_generator.hex(),
        "crc_check": "29B1",
        "header_vectors_checked": len(vectors),
        "capacity_rows": capacity_rows(),
        "scope_limit": (
            "Arithmetic, generator, CRC, header and permutation checks only; "
            "not a full matrix encoder/decoder or image/physical-channel test."
        ),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
