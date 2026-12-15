import p026_c32 as c
import numpy as np,cv2,random,json,hashlib,struct
from itertools import product
from pathlib import Path

def decode(im,k,adaptive):
 n=len(im)//8;g=n-8; a=im.reshape(n,8,n,8,3).transpose(0,2,1,3,4)[:,:,4-k//2:4+k//2,4-k//2:4+k//2].mean((2,3))[4:-4,4:-4]
 _,slots,cells=c.V.layout(g);bits=[int(a[y,x].mean()>127) for y,x in slots[:336]];h=c.V.unbits([int(sum(bits[i+t*112] for t in range(3))>=2) for i in range(112)])
 magic,rev,method,gg,b,p,l,crc=struct.unpack('>HBBHBBIH',h);j=len(cells)*5//2040
 if (magic,rev,method,gg,b,p)!=(0x5644,0,32,g,5,1) or c.V.crc(h[:12])!=crc or l>223*j-32:raise ValueError('header')
 v=np.array([a[y,x] for y,x in cells[:408*j]]);s=((v[:,None]-c.P)**2).sum(2).argmin(1);stream=c.V.unbits([int(t)>>k&1 for t in s for k in range(4,-1,-1)]);d=np.sort(((v[:,None]-c.P)**2).sum(2),axis=1);conf=np.repeat(d[:,1]-d[:,0],5).reshape(-1,8).min(1)
 blocks=[]
 for i in range(j):
  rank=np.argsort(conf[i::j],kind='stable'); block=stream[i::j]
  for count in ((0,4,8,12,16,24,32) if adaptive else (0,)):
   try: blocks.append(c.dec(block,32,rank[:count])[:223]);break
   except ValueError:pass
  else:raise ValueError('block')
 f=b''.join(blocks)
 if f[l:l+32]!=hashlib.sha256(f[:l]).digest() or any(f[l+32:]):raise ValueError('integrity')
 return f[:l]
def main():
 p=np.array(list(product(range(44,213,24),(112,144),(112,144))),np.uint8);c.P=cv2.cvtColor(p.reshape(-1,1,3),cv2.COLOR_YCrCb2RGB).reshape(-1,3).astype(float)
 rows=[]
 for g in (96,192):
  raw=random.Random(36001+g).randbytes(((g-16)**2*5//2040)*223-32);im=c.encode(g,raw);n=len(im)
  for offset in (0,3,7):
   x=cv2.copyMakeBorder(im,offset,8,offset,8,cv2.BORDER_CONSTANT,value=(255,255,255));_,b=cv2.imencode('.jpg',x[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,20]);x=cv2.imdecode(b,1)[offset:offset+n,offset:offset+n,::-1]
   for k in (4,):
    for adaptive in (False,True):
     try:exact=decode(x,k,adaptive)==raw
     except ValueError:exact=False
     rows.append([g,offset,k,adaptive,exact]);print(rows[-1],flush=True)
 Path(__file__).with_name('erasure-results.json').write_text(json.dumps(rows))
if __name__=='__main__':main()
