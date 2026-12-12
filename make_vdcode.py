"""Generate a self-describing VDCode card without changing M001."""
import argparse
from pathlib import Path
from decoder import E, np
from PIL import Image, ImageDraw

def make_card(data, output):
    g = next((g for g in (64,96,128,192) if len(data)<=223*E.V.params(g,3)[0]-32), None)
    if g is None:
        raise ValueError("payload exceeds 3313 bytes")
    m = np.array([list(map(int,row)) for row in E.V.encode(g,3,data)["matrix"]], np.int8)
    # Exact integer modules; width is divisible by 10 and 4.
    s = (g+8)*8
    w = s*5//4
    card = Image.new("L",(w,w*5//4),255)
    card.paste(Image.fromarray(E.render(m,8)),(w//10,w//5))
    draw = ImageDraw.Draw(card)
    draw.text((w//10,w//20),"VDCode / Visual Data Code",fill=0)
    draw.text((w//10,w//10),"M001 / revision 0 / Profile 3",fill=0)
    draw.text((w//10,w+10),"github.com/114qq/VisualData",fill=0)
    draw.text((w//10,w+30),"Decoder: python decoder.py image.png",fill=0)
    card.save(output)

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input")
    p.add_argument("output")
    a=p.parse_args()
    make_card(Path(a.input).read_bytes(),a.output)
