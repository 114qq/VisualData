from p026_adaptivechase import *
import sys,time
p=np.array(list(product(range(44,213,24),(112,144),(112,144))),np.uint8)
c.P=cv2.cvtColor(p.reshape(-1,1,3),cv2.COLOR_YCrCb2RGB).reshape(-1,3).astype(float)
models=[]
for y,x in [(0,0),(3,3),(5,5),(5,11),(7,2),(15,15)]:
 t=[sample(96,s,y,x) for s in (43001,43002)]; v=np.concatenate([a[0] for a in t]); lab=np.concatenate([a[1] for a in t]); mu=np.array([v[lab==k].mean(0) for k in range(32)]); cov=np.cov((v-mu[lab]).T)+np.eye(3); models.append((mu,np.linalg.inv(cov),np.linalg.slogdet(cov)[1]))
def decode(pred):
 obs=np.packbits(((pred[:,None]>>np.arange(4,-1,-1))&1).ravel()); j=len(obs)//255
 try:
  f=b''.join(c.dec(bytes(obs[i::j]),32)[:223] for i in range(j)); return f[:-32] if hashlib.sha256(f[:-32]).digest()==f[-32:] else None
 except ValueError:return None
for i in range(int(sys.argv[1]),int(sys.argv[2])):
 y,x=divmod(i,16); v,_,_,raw=sample(192,70193,y,x)
 t=time.perf_counter(); base=decode(((v[:,None]-c.P)**2).sum(2).argmin(1)); bt=time.perf_counter()-t
 t=time.perf_counter(); cand=[]
 for mu,W,ld in models:
  d=v[:,None]-mu; d=np.einsum('nki,ij,nkj->nk',d,W,d); cand.append((float(d.min(1).mean()+ld),d.argmin(1)))
 auto=None
 for _,pred in sorted(cand,key=lambda a:a[0]):
  auto=decode(pred)
  if auto is not None:break
 at=time.perf_counter()-t
 t=time.perf_counter(); out,b,e,h,ch,k=recover_adaptive(v,models); dt=time.perf_counter()-t
 assert ch==b*7*{0:0,4:10,8:36,12:78}[k]
 print(json.dumps(dict(i=i,base=base==raw,auto=auto==raw,adaptive=out==raw,wrong=any(z is not None and z!=raw for z in (base,auto,out)),missing=b,erasures=e,chase=ch,stage=k,hash_attempts=h,seconds=[round(z,6) for z in (bt,at,dt)])),flush=True)
