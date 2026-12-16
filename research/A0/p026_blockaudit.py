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
 p=np.array(list(product(range(44,213,24),(112,144),(112,144))),np.uint8); c.P=cv2.cvtColor(p.reshape(-1,1,3),cv2.COLOR_YCrCb2RGB).reshape(-1,3).astype(float)
 models=[]
 for y,x in [(0,0),(3,3),(5,5),(5,11),(7,2),(15,15)]:
  t=[sample(96,s,y,x) for s in (43001,43002)]; v=np.concatenate([a[0] for a in t]); lab=np.concatenate([a[1] for a in t]); mu=np.array([v[lab==k].mean(0) for k in range(32)]); cov=np.cov((v-mu[lab]).T)+np.eye(3); models.append((mu,np.linalg.inv(cov)))
 phases=[(1,14),(3,3),(4,4),(5,5),(9,10),(12,4),(13,3),(14,7),(15,2),(15,10),(15,14)]
 with Path('blockaudit.jsonl').open('w') as f:
  for seed in (48193,49193):
   for y,x in phases:
    v,labels,ref,raw=sample(192,seed,y,x)
    preds=[((v[:,None]-c.P)**2).sum(2).argmin(1)]
    for mu,W in models:
     d=v[:,None]-mu; preds.append(np.einsum('nki,ij,nkj->nk',d,W,d).argmin(1))
    E=np.array([(np.packbits(((p[:,None]>>np.arange(4,-1,-1))&1).ravel())!=ref).reshape(255,75).sum(0) for p in preds])
    row=dict(seed=seed,y=y,x=x,errors=E.tolist(),global_max=int(E.max(1).min()),oracle_max=int(E.min(0).max()),uncovered=int((E.min(0)>16).sum()),bad=(E>16).sum(1).tolist())
    f.write(json.dumps(row)+'\n')
if __name__=='__main__':main()
