"""Check optimized application sampling against the unchanged M001 reference."""

import tempfile
from pathlib import Path

from decoder import E, decode_raster, load_raster, np, sample_grid
from make_vdcode import make_card


def check_samples():
    rng = np.random.default_rng(30111)
    cells = 0
    for grid in (64, 96, 128, 192):
        side = grid + 8
        for height, width in ((side, side), (side * 2 + 3, side * 3 + 1), (900, 720), (577, 581)):
            source = rng.integers(0, 256, size=(height, width), dtype=np.uint8)
            # Include non-contiguous input, as used by the portrait fallback.
            image = source[:, ::-1]
            assert np.array_equal(sample_grid(image, grid), E.sample(image, grid)), (grid, height, width)
            cells += side * side
    # Medians of 95.5 and 159.5 must retain their fractional part.
    stripes = np.tile(np.array([0, 95, 96, 0, 0, 159, 160, 0], np.uint8), (72, 36))
    assert np.array_equal(sample_grid(stripes, 64), E.sample(stripes, 64))
    assert sample_grid(stripes, 64)[0].tolist() == [0, 1] * 36
    print(f"Seed 30111: {cells + 72**2} exact reference cell decisions including threshold cases")


def check_inspection():
    payload = b"Read diagnostics\r\n"
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "sample.png"
        make_card(payload, path)
        card = load_raster(path)
    report = {}
    assert decode_raster(card, report) == payload
    assert report == dict(width=720, height=900, trials=32, grid=64, rotation_ccw=0, region=[72, 144, 576, 576])
    print("Portrait", report)
    symbol = card[144:720, 72:648]
    for turns in range(4):
        image = np.rot90(symbol, -turns)
        assert decode_raster(image, report) == payload
        assert report["region"] == [0, 0, 576, 576] and report["trials"] == 16
        assert report["rotation_ccw"] == turns * 90
        print("Direct", report)
    damaged = symbol.copy()
    damaged[32:40, 32:40] = 255 - damaged[32:40, 32:40]
    for image, trials in ((damaged, 16), (symbol[:, :400], 16), (np.zeros((20, 20), np.uint8), 0)):
        try:
            decode_raster(image, report)
        except ValueError as exc:
            assert str(exc) == "no unique valid grid"
        else:
            raise AssertionError("invalid grid accepted")
        assert report == dict(width=image.shape[1], height=image.shape[0], trials=trials)
        print("Rejected", report)


if __name__ == "__main__":
    check_samples()
    check_inspection()
    print("Read sampling regression passed")
