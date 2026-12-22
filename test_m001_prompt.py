import tempfile
from pathlib import Path
from decoder import decode_image
from make_vdcode import make_card


def main():
    samples = [b'', b'  spaces  ', b'line1\r\nline2\n\n', '中文提示词'.encode(), 'emoji 🚀'.encode(), b'## Markdown\n```py\npass\n```']
    with tempfile.TemporaryDirectory() as d:
        for i, payload in enumerate(samples):
            image = Path(d) / f'{i}.png'
            make_card(payload, image)
            assert decode_image(image) == payload
        try:
            make_card(b'x' * 3314, Path(d) / 'oversize.png')
        except ValueError:
            pass
        else:
            raise AssertionError('oversize payload accepted')
    print('prompt byte-preservation tests passed')


if __name__ == '__main__':
    main()
