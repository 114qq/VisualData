import hashlib,struct,random,json
from pathlib import Path
import numpy as np,cv2
import verify as V
from check import enc,dec
P=np.array([(r,g,b) for r in (32,224) for g in (32,96,160,224) for b in (32,224)],dtype=float)
def encode(g,raw):
 m,slots,cells=V.layout(g); j=len(cells)*4//2040; l=len(raw)
 assert l<=223*j-32
 h=struct.pack('>HBBHBBI',0x5644,0,16,g,4,1,l);h+=struct.pack('>H',V.crc(h))
 a=np.repeat(np.array(m)[:,:,None],3,axis=2).astype(np.uint8)*255
 for (y,x),bit in zip(slots,V.bits(h)*3):a[y,x]=255*bit
 f=(raw+hashlib.sha256(raw).digest()).ljust(j*223,b'\0'); blocks=[enc(f[i:i+223],32) for i in range(0,len(f),223)]
 stream=bytes(blocks[i][k] for k in range(255) for i in range(j))
 for (y,x),s in zip(cells,[v for t in stream for v in (t>>4,t&15)]):a[y,x]=P[s]
 return np.repeat(np.repeat(np.pad(a,((4,4),(4,4),(0,0)),constant_values=255),8,0),8,1)
def decode(im,k):
 n=im.shape[0]//8;g=n-8
 if g not in (96,192) or im.shape!=(n*8,n*8,3):raise ValueError('shape')
 a=im.reshape(n,8,n,8,3).transpose(0,2,1,3,4)[:,:,4-k//2:4+k//2,4-k//2:4+k//2].mean((2,3))[4:-4,4:-4]
 _,slots,cells=V.layout(g); bits=[int(a[y,x].mean()>127) for y,x in slots[:336]]; h=V.unbits([int(sum(bits[i+t*112] for t in range(3))>=2) for i in range(112)])
 magic,rev,method,gg,b,p,l,c=struct.unpack('>HBBHBBIH',h);j=len(cells)*4//2040
 if (magic,rev,method,gg,b,p)!=(0x5644,0,16,g,4,1) or V.crc(h[:12])!=c or l>223*j-32:raise ValueError('header')
 v=np.array([a[y,x] for y,x in cells[:510*j]]);s=((v[:,None]-P)**2).sum(2).argmin(1);stream=bytes((s[::2]*16+s[1::2]).tolist());f=b''.join(dec(stream[i::j],32)[:223] for i in range(j))
 if f[l:l+32]!=hashlib.sha256(f[:l]).digest() or any(f[l+32:]):raise ValueError('integrity')
 return f[:l]
def main():
 rows=[];out=Path(__file__).parent
 for g in (96,192):
  raw=random.Random(25000+g).randbytes(((g-16)**2*4//2040)*223-32);im=encode(g,raw);cv2.imwrite(str(out/f'C16-{g}.png'),cv2.cvtColor(im,cv2.COLOR_RGB2BGR))
  for sigma in (0,1,2,3,4):
   x=cv2.GaussianBlur(im,(0,0),sigma) if sigma else im
   for k in (8,2):
    try:ok=decode(x,k)==raw;error=''
    except ValueError as e:ok=False;error=str(e)
    rows.append(dict(g=g,bytes=len(raw),sigma=sigma,window=k,exact=ok,error=error))
  assert decode(im,2)==raw
 (out/'results.json').write_text(json.dumps(rows,indent=2));print(json.dumps(rows))
if __name__=='__main__':main()
