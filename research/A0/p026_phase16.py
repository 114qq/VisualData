import numpy as np,cv2,random,json,hashlib
from itertools import product
from pathlib import Path
try: import p026_c32 as c
except ImportError: import c32 as c

def main():
 p=np.array(list(product(range(44,213,24),(112,144),(112,144))),np.uint8);c.P=cv2.cvtColor(p.reshape(-1,1,3),cv2.COLOR_YCrCb2RGB).reshape(-1,3).astype(float)
 rows=[]
 for g in (96,192):
  j=(g-16)**2*5//2040;raw=random.Random(42001+g).randbytes(j*223-32);im=c.encode(g,raw);n=len(im);_,_,cells=c.V.layout(g);coords=np.array(cells[:408*j])+4
  f=raw+hashlib.sha256(raw).digest();ref=np.array([list(c.enc(f[i:i+223],32)) for i in range(0,len(f),223)],dtype=np.uint8).T.ravel()
  for y,x in product(range(16),repeat=2):
   z=cv2.copyMakeBorder(im,y,8,x,8,cv2.BORDER_CONSTANT,value=(255,255,255));_,b=cv2.imencode('.jpg',z[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,20,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_420]);z=cv2.imdecode(b,1)[y:y+n,x:x+n,::-1]
   a=z.reshape(n//8,8,n//8,8,3).transpose(0,2,1,3,4)[:,:,2:6,2:6].mean((2,3));v=a[coords[:,0],coords[:,1]];s=((v[:,None]-c.P)**2).sum(2).argmin(1);obs=np.packbits(((s[:,None]>>np.arange(4,-1,-1))&1).ravel());e=(obs!=ref).reshape(255,j).sum(0);rows.append([g,y,x,int(e.sum()),int(e.max()),int((e<=16).sum()),int((e<=32).sum())])
 Path(__file__).with_name('phase16-results.json').write_text(json.dumps(rows))
if __name__=='__main__':main()
