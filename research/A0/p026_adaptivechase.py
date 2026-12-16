from p026_blockfusion import *
from itertools import islice

def recover_adaptive(v,models):
 cand=[]
 for mu,W,ld in models:
  d=v[:,None]-mu; d=np.einsum('nki,ij,nkj->nk',d,W,d); cand.append((float(d.min(1).mean()+ld),d))
 ds=[d for _,d in sorted(cand,key=lambda a:a[0])]+[((v[:,None]-c.P)**2).sum(2)]
 streams=[]; conf=[]; bitconf=[]
 for d in ds:
  pred=d.argmin(1); streams.append(np.packbits(((pred[:,None]>>np.arange(4,-1,-1))&1).ravel()).reshape(255,75))
  margin=np.stack([np.abs(d[:,(np.arange(32)&(1<<k))==0].min(1)-d[:,(np.arange(32)&(1<<k))!=0].min(1)) for k in range(4,-1,-1)],axis=1)
  bitconf.append(margin.reshape(255,75,8))
  conf.append(margin.reshape(-1,8).min(1).reshape(255,75))
 blocks=[[] for _ in range(75)]
 for stream in streams:
  for j in range(75):
   try: b=c.dec(bytes(stream[:,j]),32)[:223]
   except ValueError: continue
   if b not in blocks[j]:blocks[j].append(b)
 missing=[j for j in range(75) if not blocks[j]]; attempts=0
 for j in missing:
  for stream,confidence in zip(streams,conf):
   order=np.argsort(confidence[:,j],kind='stable')
   for n in (4,8,12,16,20,24,28):
    attempts+=1
    try:b=c.dec(bytes(stream[:,j]),32,order[:n].tolist())[:223]
    except ValueError:continue
    if b not in blocks[j]:blocks[j].append(b)
 chase=0; tried=0
 def verify():
  nonlocal tried
  if all(blocks):
   for parts in islice(product(*blocks),1024):
    tried+=1; f=b''.join(parts)
    if hashlib.sha256(f[:-32]).digest()==f[-32:]:return f[:-32]
 out=verify(); completed=0
 for K in (4,8,12):
  if out is not None:break
  for j in missing:
   for stream,bc in zip(streams,bitconf):
    order=np.argsort(bc[:,j,:].ravel(),kind='stable')[:K].tolist()
    prev=0 if K==4 else K-4
    for a,b in __import__('itertools').combinations(range(-1,K),2):
     if b<prev:continue
     z=stream[:,j].copy()
     for t in (a,b):
      if t>=0:
       k=order[t]; z[k//8]^=1<<(7-k%8)
     chase+=1
     try:w=c.dec(bytes(z),32)[:223]
     except ValueError:continue
     if w not in blocks[j]:blocks[j].append(w)
  completed=K; out=verify()
 return out,len(missing),attempts,tried,chase,completed
def main():
 p=np.array(list(product(range(44,213,24),(112,144),(112,144))),np.uint8); c.P=cv2.cvtColor(p.reshape(-1,1,3),cv2.COLOR_YCrCb2RGB).reshape(-1,3).astype(float)
 models=[]
 for y,x in [(0,0),(3,3),(5,5),(5,11),(7,2),(15,15)]:
  t=[sample(96,s,y,x) for s in (43001,43002)]; v=np.concatenate([a[0] for a in t]); lab=np.concatenate([a[1] for a in t]); mu=np.array([v[lab==k].mean(0) for k in range(32)]); cov=np.cov((v-mu[lab]).T)+np.eye(3); models.append((mu,np.linalg.inv(cov),np.linalg.slogdet(cov)[1]))
 with Path('adaptivechase.jsonl').open('w') as f:
  for seed,y,x in [(48193,3,3),(48193,5,5),(48193,12,4),(48193,13,3),(49193,13,3),(50193,3,3),(50193,5,5),(50193,13,3)]:
   v,_,_,raw=sample(192,seed,y,x); out,b,a,t,h,k=recover_adaptive(v,models); row=dict(seed=seed,y=y,x=x,hard_missing=b,stage=k,erasures=a,tried=t,chase=h,exact=out==raw,wrong=out is not None and out!=raw)
   f.write(json.dumps(row)+'\n')
if __name__=='__main__':main()
