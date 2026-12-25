import tempfile
from pathlib import Path

import cv2
import numpy as np

from decoder import E, decode_image


def main():
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / 'matrix.png'
        for grid in (64, 96, 128, 192):
            blocks, _, _ = E.V.params(grid, 3)
            limit = 223 * blocks - 32
            payload = bytes(i % 251 for i in range(limit))
            matrix = E.V.encode(grid, 3, payload)['matrix']
            raster = E.render(np.array([list(map(int, row)) for row in matrix], dtype=np.int8))
            assert cv2.imwrite(str(path), raster)
            assert decode_image(path) == payload
            try:
                E.V.encode(grid, 3, payload + b'x')
            except ValueError as exc:
                assert str(exc) == 'length'
            else:
                raise AssertionError(f'grid {grid} accepted over-limit payload')
    print('all four M001 profile-3 source boundaries round-trip and reject +1 byte')


if __name__ == '__main__':
    main()
