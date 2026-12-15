import hashlib,struct,random,json
from pathlib import Path
import numpy as np,cv2
import verify as V
from check import enc,dec
P=np.array([(r,g,b) for r in (32,96,160,224) for g in (32,96,160,224) for b in (32,224)],float)
def encode(g,raw):
 m,slots,cells=V.layout(g);j=len(cells)*5//2040;l=len(raw)
 assert l<=223*j-32
 h=struct.pack('>HBBHBBI',0x5644,0,32,g,5,1,l);h+=struct.pack('>H',V.crc(h))
 a=np.repeat(np.array(m)[:,:,None],3,axis=2).astype(np.uint8)*255
 for (y,x),bit in zip(slots,V.bits(h)*3):a[y,x]=255*bit
 f=(raw+hashlib.sha256(raw).digest()).ljust(j*223,b'\0');blocks=[enc(f[i:i+223],32) for i in range(0,len(f),223)]
 stream=bytes(blocks[i][k] for k in range(255) for i in range(j));bits=V.bits(stream)
 for (y,x),i in zip(cells,range(0,len(bits),5)):a[y,x]=P[sum(bits[i+t]<<(4-t) for t in range(5))]
 return np.repeat(np.repeat(np.pad(a,((4,4),(4,4),(0,0)),constant_values=255),8,0),8,1)
def decode(im):
 n=im.shape[0]//8;g=n-8
 if g not in (96,192) or im.shape!=(n*8,n*8,3):raise ValueError('shape')
 a=im.reshape(n,8,n,8,3).transpose(0,2,1,3,4)[:,:,3:5,3:5].mean((2,3))[4:-4,4:-4]
 _,slots,cells=V.layout(g);bits=[int(a[y,x].mean()>127) for y,x in slots[:336]];h=V.unbits([int(sum(bits[i+t*112] for t in range(3))>=2) for i in range(112)])
 magic,rev,method,gg,b,p,l,c=struct.unpack('>HBBHBBIH',h);j=len(cells)*5//2040
 if (magic,rev,method,gg,b,p)!=(0x5644,0,32,g,5,1) or V.crc(h[:12])!=c or l>223*j-32:raise ValueError('header')
 v=np.array([a[y,x] for y,x in cells[:408*j]]);s=((v[:,None]-P)**2).sum(2).argmin(1);stream=V.unbits([int(t)>>k&1 for t in s for k in range(4,-1,-1)]);f=b''.join(dec(stream[i::j],32)[:223] for i in range(j))
 if f[l:l+32]!=hashlib.sha256(f[:l]).digest() or any(f[l+32:]):raise ValueError('integrity')
 return f[:l]
def restore(im,s,k):
 h,w=im.shape[:2];y=np.fft.fftfreq(h)[:,None];x=np.fft.rfftfreq(w)[None,:];H=np.exp(-2*np.pi**2*s*s*(x*x+y*y));return np.clip(np.fft.irfft2(np.fft.rfft2(im.astype(float),axes=(0,1))*(H/(H*H+k))[:,:,None],s=(h,w),axes=(0,1)),0,255).astype(np.uint8)
def main():
 rows=[]
 for g in (96,192):
  raw=random.Random(29001+g).randbytes(((g-16)**2*5//2040)*223-32);im=encode(g,raw);cv2.imwrite(f'C32-{g}.png',cv2.cvtColor(im,cv2.COLOR_RGB2BGR));assert decode(im)==raw
  for sigma in (0,2.5,3.5,4):
   x=cv2.GaussianBlur(im,(0,0),sigma) if sigma else im.copy()
   if sigma:x=np.clip(x.astype(float)+np.random.default_rng(29001+g+int(sigma*10)).normal(0,8,x.shape),0,255).astype(np.uint8)
   chosen=None;direct=False
   for s,k in [(0,0),(3,.01),(2,.01),(4,.01),(4,.003),(3,.003)]:
    try:
     if decode(restore(x,s,k) if s else x)==raw:chosen=[s,k];direct=s==0;break
    except ValueError:pass
   row=dict(g=g,bytes=len(raw),sigma=sigma,direct=direct,exact=chosen is not None,chosen=chosen);rows.append(row);print(row,flush=True)
 Path('results.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':main()
