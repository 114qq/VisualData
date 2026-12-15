import numpy as np,cv2,random,json,hashlib
from itertools import product
from pathlib import Path
try: import p026_c32 as c
except ImportError: import c32 as c

def sample(g,seed,o):
 j=(g-16)**2*5//2040; raw=random.Random(seed).randbytes(j*223-32); im=c.encode(g,raw); n=len(im)
 _,_,cells=c.V.layout(g); coords=np.array(cells[:408*j])+4
 x=cv2.copyMakeBorder(im,o,8,o,8,cv2.BORDER_CONSTANT,value=(255,255,255)); _,b=cv2.imencode('.jpg',x[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,20]); x=cv2.imdecode(b,1)[o:o+n,o:o+n,::-1]
 a=x.reshape(n//8,8,n//8,8,3).transpose(0,2,1,3,4)[:,:,2:6,2:6].mean((2,3)); v=a[coords[:,0],coords[:,1]]
 f=raw+hashlib.sha256(raw).digest(); ref=np.array([list(c.enc(f[i:i+223],32)) for i in range(0,len(f),223)],dtype=np.uint8).T.ravel(); labels=np.unpackbits(ref).reshape(-1,5)@np.array([16,8,4,2,1]); return v,labels,ref,raw

def main():
 p=np.array(list(product(range(44,213,24),(112,144),(112,144))),np.uint8); c.P=cv2.cvtColor(p.reshape(-1,1,3),cv2.COLOR_YCrCb2RGB).reshape(-1,3).astype(float)
 rows=[]
 for o in (0,3,7):
  train=[sample(96,s,o) for s in (38001,38002)]; v=np.concatenate([t[0] for t in train]); y=np.concatenate([t[1] for t in train]); mu=np.array([v[y==k].mean(0) for k in range(32)]); cov=np.cov((v-mu[y]).T)+np.eye(3); inv=np.linalg.inv(cov)
  for g in (96,192):
   v,y,ref,raw=sample(g,39001+g,o); j=len(ref)//255
   for name,m,W in [('euclidean',c.P,np.eye(3)),('mahalanobis',mu,inv)]:
    d=v[:,None]-m; pred=np.einsum('nki,ij,nkj->nk',d,W,d).argmin(1); obs=np.packbits(((pred[:,None]>>np.arange(4,-1,-1))&1).ravel()); err=obs!=ref
    try:
     f=b''.join(c.dec(bytes(obs[i::j]),32)[:223] for i in range(j)); exact=f==raw+hashlib.sha256(raw).digest()
    except ValueError: exact=False
    row=dict(g=g,offset=o,method=name,symbol_errors=int((pred!=y).sum()),byte_errors=int(err.sum()),max_block_errors=max(int(err[i::j].sum()) for i in range(j)),payload_exact=exact); rows.append(row);print(row,flush=True)
 Path(__file__).with_name('classifier-results.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':main()
