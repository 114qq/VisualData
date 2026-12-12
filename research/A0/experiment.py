import cv2, numpy as np, hashlib, struct, json, random
from pathlib import Path
import verify as V
from check import dec
ROOT=Path(__file__).parent

def decode(m):
 g=len(m)-8
 if g not in (64,96,128,192) or m.shape!=(g+8,g+8) or not np.isin(m,[-1,0,1]).all():raise ValueError('matrix')
 base,slots,data=V.layout(g); fixed=np.ones(m.shape,bool)
 for y,x in slots+data:fixed[y+4,x+4]=False
 expected=np.pad(np.array(base),4,constant_values=1)
 if np.any(m[fixed]!=expected[fixed]):raise ValueError('fixed')
 raw=[m[y+4,x+4] for y,x in slots[:336]]; hb=[]
 for i in range(112):
  a=[raw[i+k*112] for k in range(3)]
  if a.count(0)>=2:hb.append(0)
  elif a.count(1)>=2:hb.append(1)
  else:raise ValueError('header vote')
 hd=V.unbits(hb); magic,rev,method,gg,b,p,l,c=struct.unpack('>HBBHBBIH',hd)
 if (magic,rev,method,gg,b)!=(0x5644,0,1,g,1) or V.crc(hd[:12])!=c:raise ValueError('header')
 j,s,a=V.params(g,p)
 if l>223*j-32:raise ValueError('length')
 bits=[int(m[y+4,x+4]) for y,x in data[:s*8]]; erased=[-1 in bits[i:i+8] for i in range(0,len(bits),8)]; placed=V.unbits([max(0,x) for x in bits]); stream=bytes(placed[a*t%s] for t in range(s)); flags=[erased[a*t%s] for t in range(s)]
 f=b''.join(dec(stream[i::j],32,[k for k,x in enumerate(flags[i::j]) if x])[:223] for i in range(j))
 if f[l:l+32]!=hashlib.sha256(f[:l]).digest() or any(f[l+32:]):raise ValueError('integrity')
 return f[:l]

def render(m,k=8):return np.repeat(np.repeat(m.astype(np.uint8)*255,k,0),k,1)
def svg(m):
 n=len(m); paths=''.join(f'M{x} {y}h1v1h-1z' for y,x in zip(*np.where(m==0)))
 return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n} {n}" width="100mm" height="100mm" shape-rendering="crispEdges"><rect width="100%" height="100%" fill="white"/><path d="{paths}" fill="black"/></svg>'
def sample(im,g):
 n=g+8; h,w=im.shape; m=np.empty((n,n),np.int8)
 for y in range(n):
  for x in range(n):
   patch=im[int((y+.25)*h/n):max(int((y+.75)*h/n),int((y+.25)*h/n)+1),int((x+.25)*w/n):max(int((x+.75)*w/n),int((x+.25)*w/n)+1)]; v=np.median(patch);m[y,x]=0 if v<96 else 1 if v>159 else -1
 return m

def read(im):
 found=[]
 for g in (64,96,128,192):
  if min(im.shape)<g+8:continue
  m=sample(im,g)
  for k in range(4):
   try:found.append(decode(np.rot90(m,k)))
   except ValueError:pass
 if len(found)!=1:raise ValueError('no unique valid grid')
 return found[0]

def main():
 rng=random.Random(20261212); records=[]; images=ROOT/'images';images.mkdir(exist_ok=True)
 for g in (64,96,128,192):
  for p in (1,3):
   j,s,a=V.params(g,p)
   for d in (b'', 'VisualData 自主编码'.encode(),rng.randbytes(223*j-32)):
    m=np.array([list(map(int,row)) for row in V.encode(g,p,d)['matrix']],np.int8);assert decode(m)==d;records.append(dict(kind='matrix_clean',g=g,p=p,length=len(d),exact=True))
 for p in (1,3):
  g=96; d='VisualData A1.1 自主视觉编码实验'.encode(); m=np.array([list(map(int,row)) for row in V.encode(g,p,d)['matrix']],np.int8); im=render(m); _,_,cells=V.layout(g); j,s,a=V.params(g,p)
  (images/f'p{p}.svg').write_text(svg(m));
  cases=[('clean',im),('rotate90',np.rot90(im)),('rotate180',np.rot90(im,2)),('rotate270',np.rot90(im,3))]
  for k in (2,3,4):cases.append((f'scale{k}',cv2.resize(im,((g+8)*k,)*2,interpolation=cv2.INTER_AREA)))
  for sigma in (1,2,4,8):cases.append((f'blur{sigma}',cv2.GaussianBlur(im,(0,0),sigma)))
  for q in (10,30,70):cases.append((f'jpeg{q}',cv2.imdecode(cv2.imencode('.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,q])[1],0)))
  for side in (4,8,16,24):
   z=im.copy();z[30*8:(30+side)*8,30*8:(30+side)*8]=127;cases.append((f'occlusion{side}',z))
  for name,z in cases:
   path=images/f'p{p}-{name}.png';cv2.imwrite(str(path),z);err=None
   try:ok=read(z)==d
   except ValueError as ex:ok=False;err=str(ex)
   records.append(dict(kind=name,g=g,p=p,exact=ok,error=err,image=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),payload_hex=d.hex()))
  for e,v in [(16,0),(0,32),(8,16),(17,0)]:
   z=m.copy(); positions=rng.sample(range(255),e+v)
   for i,t in enumerate(positions):
    y,x=cells[(a*(j*t)%s)*8];z[y+4,x+4]=-1 if i<v else 1-z[y+4,x+4]
   try:ok=decode(z)==d;err=None
   except ValueError as ex:ok=False;err=str(ex)
   if 2*e+v<=32:assert ok
   records.append(dict(kind='byte_damage',p=p,e=e,v=v,positions=positions,exact=ok,error=err))
  z=m.copy();z[4,4]=1
  try:decode(z);raise AssertionError('fixed accepted')
  except ValueError as ex:assert str(ex)=='fixed';records.append(dict(kind='fixed_rejection',p=p,exact=False,rejected=True))
 assert all(x['exact'] for x in records if x['kind'] in ('clean','matrix_clean','rotate90','rotate180','rotate270'))
 (ROOT/'results.json').write_text(json.dumps(dict(seed=20261212,opencv=cv2.__version__,numpy=np.__version__,records=records),indent=2)+'\n');print([(p,[(x['kind'],x['exact']) for x in records if x.get('p')==p and 'image'in x]) for p in (1,3)])
if __name__=='__main__':main()
