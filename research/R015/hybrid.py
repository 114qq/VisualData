from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import argparse

def make_hybrid(card, payload, output, font_path):
    text=Path(payload).read_bytes().decode('utf-8')
    src=Image.open(card).convert('RGB')
    w=src.width
    font=ImageFont.truetype(font_path,36,index=2)
    lines=[]
    for paragraph in text.split('\n'):
        line=''
        for ch in paragraph:
            if font.getlength(line+ch)>w-100:
                lines.append(line); line=''
            line+=ch
        lines.append(line)
    h=src.height+160+len(lines)*54
    out=Image.new('RGB',(w,h),'white');out.paste(src,(0,0))
    d=ImageDraw.Draw(out); y=src.height+25
    d.text((50,y),'VDCode-AI | IMAGE PROMPT',font=font,fill='black');y+=65
    for line in lines:
        d.text((50,y),line,font=font,fill='black');y+=54
    d.text((50,y+15),'END OF PAYLOAD',font=font,fill='black')
    out.save(output)
    return src.height

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('card');p.add_argument('payload');p.add_argument('output');p.add_argument('font');a=p.parse_args();make_hybrid(a.card,a.payload,a.output,a.font)
