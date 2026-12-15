import numpy as np,cv2,random,json,hashlib
from itertools import product
from pathlib import Path
try: import p026_c32 as c
except ImportError: import c32 as c

def main():
 p=np.array(list(product(range(44,213,24),(112,144),(112,144))),np.uint8);c.P=cv2.cvtColor(p.reshape(-1,1,3),cv2.COLOR_YCrCb2RGB).reshape(-1,3).astype(float)
 rows=[]; labels=(np.arange(32)[:,None]>>np.arange(4,-1,-1))&1
 for g in (96,192):
  j=(g-16)**2*5//2040;raw=random.Random(37001+g).randbytes(j*223-32);im=c.encode(g,raw);n=len(im);_,_,cells=c.V.layout(g);coords=np.array(cells[:408*j])+4
  frame=raw+hashlib.sha256(raw).digest();ref=np.array([list(c.enc(frame[i:i+223],32)) for i in range(0,len(frame),223)]).T.ravel()
  for o in (0,3,7):
   x=cv2.copyMakeBorder(im,o,8,o,8,cv2.BORDER_CONSTANT,value=(255,255,255));_,b=cv2.imencode('.jpg',x[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,20]);x=cv2.imdecode(b,1)[o:o+n,o:o+n,::-1]
   a=x.reshape(n//8,8,n//8,8,3).transpose(0,2,1,3,4)[:,:,2:6,2:6].mean((2,3));v=a[coords[:,0],coords[:,1]];d=((v[:,None]-c.P)**2).sum(2);obs=np.packbits(labels[d.argmin(1)].ravel());ds=np.sort(d,axis=1)
   margins=np.stack([abs(d[:,labels[:,k]==0].min(1)-d[:,labels[:,k]==1].min(1)) for k in range(5)],axis=1)
   for name,conf in [('symbol',np.repeat(ds[:,1]-ds[:,0],5)),('bit',margins.ravel())]:
    conf=conf.reshape(-1,8).min(1);hits=errors=feasible=0
    for i in range(j):
     err=obs[i::j]!=ref[i::j];rank=np.argsort(conf[i::j],kind='stable');e=int(err.sum());errors+=e;hits+=int(err[rank[:32]].sum());feasible+=any(2*(e-int(err[rank[:s]].sum()))+s<=32 for s in (0,4,8,12,16,24,32))
    row=dict(g=g,offset=o,method=name,errors=errors,hits=hits,feasible=feasible,blocks=j);rows.append(row);print(row,flush=True)
 Path(__file__).with_name('bit-results.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':main()
