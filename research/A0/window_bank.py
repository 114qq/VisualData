import c32 as c
import numpy as np, cv2, random, hashlib, json, time
from itertools import product
c.P=cv2.cvtColor(np.array(list(product(range(44,213,24),(112,144),(112,144))),np.uint8).reshape(-1,1,3),cv2.COLOR_YCrCb2RGB).reshape(-1,3).astype(float)
WINS=(4,6,8)
def sample(g,seed,q,sub,y,x):
 j=(g-16)**2*5//2040; raw=random.Random(seed).randbytes(j*223-32); im=c.encode(g,raw); n=len(im)
 z=cv2.copyMakeBorder(im,y,8,x,8,cv2.BORDER_CONSTANT,value=(255,255,255)); ok,b=cv2.imencode('.jpg',z[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,q,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_420 if sub==420 else cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); assert ok
 z=cv2.imdecode(b,1)[y:y+n,x:x+n,::-1]; a=z.reshape(n//8,8,n//8,8,3).transpose(0,2,1,3,4); _,_,cells=c.V.layout(g); coords=np.array(cells[:408*j])+4; a=a[coords[:,0],coords[:,1]]
 f=raw+hashlib.sha256(raw).digest(); ref=np.array([list(c.enc(f[i:i+223],32)) for i in range(0,len(f),223)],dtype=np.uint8).T.ravel(); lab=np.unpackbits(ref).reshape(-1,5)@np.array([16,8,4,2,1]); return {w:a[:,(8-w)//2:(8+w)//2,(8-w)//2:(8+w)//2].mean((1,2)) for w in WINS},lab,raw

def decode(pred):
 obs=np.packbits(((pred[:,None]>>np.arange(4,-1,-1))&1).ravel()); j=len(obs)//255
 try:
  f=b''.join(c.dec(bytes(obs[i::j]),32)[:223] for i in range(j)); return f[:-32] if hashlib.sha256(f[:-32]).digest()==f[-32:] else None
 except ValueError:return None

def train():
 bank={w:[] for w in WINS}
 for q,sub,y in product((10,20,50),(420,444),(0,5)):
  t=[sample(96,s,q,sub,y,y) for s in (81001,81002)]; lab=np.concatenate([a[1] for a in t])
  for w in WINS:
   v=np.concatenate([a[0][w] for a in t]); mu=np.array([v[lab==k].mean(0) for k in range(32)]); cov=np.cov((v-mu[lab]).T)+np.eye(3); bank[w].append((mu,np.linalg.inv(cov),np.linalg.slogdet(cov)[1]))
 return bank

def recover(v,models):
 ranked=[]
 for mu,W,ld in models:
  d=v[:,None]-mu; d=np.einsum('nki,ij,nkj->nk',d,W,d); ranked.append((float(d.min(1).mean()+ld),d.argmin(1)))
 for i,(_,pred) in enumerate(sorted(ranked,key=lambda a:a[0])[:3],1):
  out=decode(pred)
  if out is not None:return out,i
 return None,3

def main():
 bank=train()
 for q,sub,(y,x) in product((14,30),(420,444),((4,13),(10,7))):
  v,_,raw=sample(192,85193,q,sub,y,x); t=time.monotonic(); base=decode(((v[4][:,None]-c.P)**2).sum(2).argmin(1)); single,n=recover(v[4],bank[4]); out=single; used=4; attempts=n
  for w in (6,8):
   if out is not None:break
   out,n=recover(v[w],bank[w]); attempts+=n; used=w
  print(json.dumps(dict(q=q,sub=sub,y=y,x=x,base=base==raw,single=single==raw,multi=out==raw,wrong=any(z is not None and z!=raw for z in (base,single,out)),window=used,attempts=attempts,seconds=round(time.monotonic()-t,3))),flush=True)
if __name__=='__main__':main()
