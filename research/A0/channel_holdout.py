from channelbank import sample_channel, c, decode, np, product, json, time, hashlib

def train():
 bank=[]
 for q,sub,y in product((10,20,50),(420,444),(0,5)):
  t=[sample_channel(96,s,y,y,q,sub) for s in (81001,81002)]
  v=np.concatenate([a[0] for a in t]); lab=np.concatenate([a[1] for a in t]); mu=np.array([v[lab==k].mean(0) for k in range(32)]); cov=np.cov((v-mu[lab]).T)+np.eye(3); bank.append(((q,sub,y),mu,np.linalg.inv(cov),np.linalg.slogdet(cov)[1]))
 return bank

def recover(v,bank):
 ranked=[]
 for key,mu,W,ld in bank:
  d=v[:,None]-mu; d=np.einsum('nki,ij,nkj->nk',d,W,d); ranked.append((float(d.min(1).mean()+ld),key,d.argmin(1)))
 top=sorted(ranked,key=lambda a:a[0])[:3]; out=None
 for _,key,pred in top:
  out=decode(pred)
  if out is not None:break
 if out is not None:return out,out,0
 blocks=[]; streams=[np.packbits(((pred[:,None]>>np.arange(4,-1,-1))&1).ravel()).reshape(255,-1) for _,_,pred in top]
 for j in range(streams[0].shape[1]):
  choices=[]
  for stream in streams:
   try:b=c.dec(bytes(stream[:,j]),32)[:223]
   except ValueError:continue
   if b not in choices:choices.append(b)
  blocks.append(choices)
 missing=sum(not b for b in blocks)
 if not missing:
  from itertools import islice
  for parts in islice(product(*blocks),1024):
   f=b''.join(parts)
   if hashlib.sha256(f[:-32]).digest()==f[-32:]:return None,f[:-32],0
 return None,None,missing

if __name__=='__main__':
 bank=train()
 for q,sub,(y,x) in product((15,35),(420,444),((2,9),(11,4))):
  v,_,raw=sample_channel(192,83193,y,x,q,sub); t=time.monotonic(); base=decode(((v[:,None]-c.P)**2).sum(2).argmin(1)); hard,fused,missing=recover(v,bank)
  print(json.dumps(dict(q=q,sub=sub,y=y,x=x,base=base==raw,bank=hard==raw,fusion=fused==raw,wrong=any(o is not None and o!=raw for o in (base,hard,fused)),missing=missing,seconds=round(time.monotonic()-t,3))),flush=True)
