from itertools import product
from pathlib import Path
import numpy as np,cv2,random,hashlib,json
try: import p026_c32 as c
except ImportError: import c32 as c

def sample(g,seed,y,x):
 j=(g-16)**2*5//2040; raw=random.Random(seed).randbytes(j*223-32); im=c.encode(g,raw); n=len(im)
 _,_,cells=c.V.layout(g); coords=np.array(cells[:408*j])+4
 z=cv2.copyMakeBorder(im,y,8,x,8,cv2.BORDER_CONSTANT,value=(255,255,255)); ok,b=cv2.imencode('.jpg',z[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,20,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_420]); assert ok
 z=cv2.imdecode(b,1)[y:y+n,x:x+n,::-1]; a=z.reshape(n//8,8,n//8,8,3).transpose(0,2,1,3,4)[:,:,2:6,2:6].mean((2,3)); v=a[coords[:,0],coords[:,1]]
 f=raw+hashlib.sha256(raw).digest(); ref=np.array([list(c.enc(f[i:i+223],32)) for i in range(0,len(f),223)],dtype=np.uint8).T.ravel(); labels=np.unpackbits(ref).reshape(-1,5)@np.array([16,8,4,2,1]); return v,labels,ref,raw

def main():
 p=np.array(list(product(range(44,213,24),(112,144),(112,144))),np.uint8); c.P=cv2.cvtColor(p.reshape(-1,1,3),cv2.COLOR_YCrCb2RGB).reshape(-1,3).astype(float); rows=[]
 for y,x in [(0,0),(3,3),(5,5),(5,11),(7,2),(15,15)]:
  train=[sample(96,s,y,x) for s in (43001,43002)]; v=np.concatenate([t[0] for t in train]); lab=np.concatenate([t[1] for t in train]); mu=np.array([v[lab==k].mean(0) for k in range(32)]); W=np.linalg.inv(np.cov((v-mu[lab]).T)+np.eye(3))
  for g in (96,192):
   v,lab,ref,raw=sample(g,44001+g,y,x); j=len(ref)//255
   for name,m,A in [('nominal',c.P,np.eye(3)),('mean',mu,np.eye(3)),('mahalanobis',mu,W)]:
    d=v[:,None]-m; pred=np.einsum('nki,ij,nkj->nk',d,A,d).argmin(1); obs=np.packbits(((pred[:,None]>>np.arange(4,-1,-1))&1).ravel()); e=obs!=ref
    try:
     f=b''.join(c.dec(bytes(obs[i::j]),32)[:223] for i in range(j)); accepted=hashlib.sha256(f[:-32]).digest()==f[-32:]; exact=accepted and f[:-32]==raw
    except ValueError: accepted=exact=False
    rows.append([g,y,x,name,int(e.sum()),int(e.reshape(255,j).sum(0).max()),bool(accepted),bool(exact)])
 Path(__file__).with_name('phaseclassifier-results.json').write_text(json.dumps(rows)); print(json.dumps(rows))
if __name__=='__main__':main()
