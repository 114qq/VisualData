from itertools import product,islice
import hashlib,json
import numpy as np
from pathlib import Path
# Use the same sampling and training definitions as the local audit.
# Repository audit has a main guard and sample returns four values.
from p026_phaseclassifier import *
def recover(v,models):
 cand=[]
 for mu,W,ld in models:
  d=v[:,None]-mu; d=np.einsum('nki,ij,nkj->nk',d,W,d); cand.append((float(d.min(1).mean()+ld),d.argmin(1)))
 preds=[p for _,p in sorted(cand,key=lambda a:a[0])]+[((v[:,None]-c.P)**2).sum(2).argmin(1)]
 streams=[np.packbits(((p[:,None]>>np.arange(4,-1,-1))&1).ravel()).reshape(255,75) for p in preds]
 blocks=[[] for _ in range(75)]; global_ok=False
 for stream in streams:
  frame=[]
  for j in range(75):
   try: b=c.dec(bytes(stream[:,j]),32)[:223]
   except ValueError: b=None
   frame.append(b)
   if b is not None and b not in blocks[j]: blocks[j].append(b)
  if all(b is not None for b in frame):
   f=b''.join(frame)
   if hashlib.sha256(f[:-32]).digest()==f[-32:]: global_ok=True
 missing=sum(not b for b in blocks); ambiguous=sum(len(b)>1 for b in blocks); tried=0
 if not missing:
  for parts in islice(product(*blocks),1024):
   tried+=1; f=b''.join(parts)
   if hashlib.sha256(f[:-32]).digest()==f[-32:]:return f[:-32],global_ok,missing,ambiguous,tried
 return None,global_ok,missing,ambiguous,tried
def main():
 p=np.array(list(product(range(44,213,24),(112,144),(112,144))),np.uint8); c.P=cv2.cvtColor(p.reshape(-1,1,3),cv2.COLOR_YCrCb2RGB).reshape(-1,3).astype(float)
 models=[]
 for y,x in [(0,0),(3,3),(5,5),(5,11),(7,2),(15,15)]:
  t=[sample(96,s,y,x) for s in (43001,43002)]; v=np.concatenate([a[0] for a in t]); lab=np.concatenate([a[1] for a in t]); mu=np.array([v[lab==k].mean(0) for k in range(32)]); cov=np.cov((v-mu[lab]).T)+np.eye(3); models.append((mu,np.linalg.inv(cov),np.linalg.slogdet(cov)[1]))
 with Path('fusion.jsonl').open('w') as f:
  for seed in (48193,49193):
   for y,x in [(1,14),(3,3),(4,4),(5,5),(9,10),(12,4),(13,3),(14,7),(15,2),(15,10),(15,14)]:
    v,_,_,raw=sample(192,seed,y,x); out,g,m,a,t=recover(v,models); row=dict(seed=seed,y=y,x=x,global_ok=g,exact=out==raw,wrong=out is not None and out!=raw,missing=m,ambiguous=a,tried=t)
    f.write(json.dumps(row)+'\n')
if __name__=='__main__':main()
