import base64, hashlib, json, textwrap, argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def run(source, out, font_path):
    out.mkdir(parents=True, exist_ok=True)
    raw=source.read_bytes(); text=raw.decode('utf-8'); b=text.encode('utf-16-be')
    # Self-contained dictionary: repeated UTF-16 code units, first occurrence order.
    units=[b[i:i+2].hex().upper() for i in range(0,len(b),2)]
    dictionary=list(dict.fromkeys(units)); alphabet='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_'
    def token(i): return alphabet[i//64]+alphabet[i%64]
    mapping={u:token(i) for i,u in enumerate(dictionary)}
    table=''.join(dictionary); stream=''.join(mapping[u] for u in units)
    def dict_decode(s):
        t,v=s.split(':'); d=[t[i:i+4] for i in range(0,len(t),4)]
        return bytes.fromhex(''.join(d[alphabet.index(v[i])*64+alphabet.index(v[i+1])] for i in range(0,len(v),2)))
    cases=[('HEX4',b.hex().upper(),bytes.fromhex,'UTF-16BE hex; read rows in order.'),('BASE32',base64.b32encode(b).decode(),base64.b32decode,'RFC 4648 Base32; decode to UTF-16BE.'),('BASE64',base64.b64encode(b).decode(),base64.b64decode,'RFC 4648 Base64; decode to UTF-16BE.'),('DICT',table+':'+stream,dict_decode,'Before colon: 4-hex dictionary entries, index 0 onward.\nAfter colon: pairs in alphabet 0-9 A-Z a-z - _ (in order).\nIndex = 64 * first value + second value; join UTF-16BE.')]
    font=ImageFont.truetype(font_path,24); records=[]
    for name,code,decode,guide in cases:
        assert decode(code).decode('utf-16-be').encode('utf-8')==raw
        rows=textwrap.wrap(code,64,break_long_words=True,break_on_hyphens=False)
        assert ''.join(rows)==code
        lines=['VDCode / M011 / '+name,*guide.splitlines(),'Read numbered rows; omit row numbers.','BEGIN']+[f'{i+1:03d} {row}' for i,row in enumerate(rows)]+['END']
        im=Image.new('RGB',(1100,40+32*len(lines)),'white'); draw=ImageDraw.Draw(im)
        for i,line in enumerate(lines):draw.text((24,20+32*i),line,font=font,fill='black')
        p=out/(name+'.png');im.save(p)
        records.append(dict(method=name,characters=len(code),rows=len(rows),width=im.width,height=im.height,pixels=im.width*im.height,exact=True,png_sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    result=dict(utf8_bytes=len(raw),unicode_characters=len(text),utf16_bytes=len(b),sha256=hashlib.sha256(raw).hexdigest(),dictionary_entries=len(dictionary),records=records)
    (out/'results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('font');a=p.parse_args();run(a.source,a.out,a.font)
