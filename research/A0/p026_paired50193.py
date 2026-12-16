from p026_blockfusion import *
from itertools import islice

def recover_soft(v,models,reference):
 cand=[]
 for mu,W,ld in models:
  d=v[:,None]-mu; d=np.einsum('nki,ij,nkj->nk',d,W,d); cand.append((float(d.min(1).mean()+ld),d))
 ds=[d for _,d in sorted(cand,key=lambda a:a[0])]+[((v[:,None]-c.P)**2).sum(2)]
 streams=[]; conf=[]
 for d in ds:
  pred=d.argmin(1); streams.append(np.packbits(((pred[:,None]>>np.arange(4,-1,-1))&1).ravel()).reshape(255,75))
  margin=np.partition(d,1,axis=1)[:,1]-d.min(1)
  conf.append(np.repeat(margin,5).reshape(-1,8).min(1).reshape(255,75))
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
 diagnostic=[j for j,b in enumerate(blocks) if reference[j] not in b]
 tried=0
 if all(blocks):
  for parts in islice(product(*blocks),1024):
   tried+=1; f=b''.join(parts)
   if hashlib.sha256(f[:-32]).digest()==f[-32:]:return f[:-32],len(missing),0,attempts,tried,diagnostic
 return None,len(missing),sum(not b for b in blocks),attempts,tried,diagnostic
def main():
 p=np.array(list(product(range(44,213,24),(112,144),(112,144))),np.uint8); c.P=cv2.cvtColor(p.reshape(-1,1,3),cv2.COLOR_YCrCb2RGB).reshape(-1,3).astype(float)
 models=[]
 for y,x in [(0,0),(3,3),(5,5),(5,11),(7,2),(15,15)]:
  t=[sample(96,s,y,x) for s in (43001,43002)]; v=np.concatenate([a[0] for a in t]); lab=np.concatenate([a[1] for a in t]); mu=np.array([v[lab==k].mean(0) for k in range(32)]); cov=np.cov((v-mu[lab]).T)+np.eye(3); models.append((mu,np.linalg.inv(cov),np.linalg.slogdet(cov)[1]))
 with Path('paired50193.jsonl').open('w') as f:
  for y,x in [(1,14),(3,3),(4,4),(5,5),(9,10),(12,4),(13,3),(14,7),(15,2),(15,10),(15,14)]:
   v,_,_,raw=sample(192,50193,y,x)
   frame=raw+hashlib.sha256(raw).digest()
   ref=[frame[i:i+223] for i in range(0,len(frame),223)]
   out,b,m,a,t,diag=recover_soft(v,models,ref)
   row=dict(y=y,x=x,exact=out==raw,wrong=out is not None and out!=raw,hard_missing=b,missing=m,attempts=a,tried=t,absent_correct_blocks=diag)
   f.write(json.dumps(row)+'\n')
if __name__=='__main__':main()
