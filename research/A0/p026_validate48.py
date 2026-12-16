import argparse,time
from p026_adaptivechase import *
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--start',type=int,default=0); ap.add_argument('--stop',type=int,default=16); args=ap.parse_args()
 p=np.array(list(product(range(44,213,24),(112,144),(112,144))),np.uint8); c.P=cv2.cvtColor(p.reshape(-1,1,3),cv2.COLOR_YCrCb2RGB).reshape(-1,3).astype(float)
 models=[]
 for y,x in [(0,0),(3,3),(5,5),(5,11),(7,2),(15,15)]:
  t=[sample(96,s,y,x) for s in (43001,43002)]; v=np.concatenate([a[0] for a in t]); lab=np.concatenate([a[1] for a in t]); mu=np.array([v[lab==k].mean(0) for k in range(32)]); cov=np.cov((v-mu[lab]).T)+np.eye(3); models.append((mu,np.linalg.inv(cov),np.linalg.slogdet(cov)[1]))
 for seed in (60193,61193,62193):
  for y in range(args.start,args.stop):
   v,_,_,raw=sample(192,seed,y,y); start=time.perf_counter()
   obs=np.packbits(((((v[:,None]-c.P)**2).sum(2).argmin(1)[:,None]>>np.arange(4,-1,-1))&1).ravel())
   try:
    f=b''.join(c.dec(bytes(obs[i::75]),32)[:223] for i in range(75)); base=f[:-32] if hashlib.sha256(f[:-32]).digest()==f[-32:] else None
   except ValueError:base=None
   bt=time.perf_counter()-start; start=time.perf_counter(); out,b,a,t,h,k=recover_adaptive(v,models); dt=time.perf_counter()-start
   assert h==b*7*{0:0,4:10,8:36,12:78}[k]
   print(json.dumps(dict(seed=seed,y=y,x=y,base=base==raw,exact=out==raw,wrong=out is not None and out!=raw,base_wrong=base is not None and base!=raw,hard_missing=b,erasures=a,chase=h,stage=k,hash_attempts=t,base_seconds=round(bt,6),seconds=round(dt,6))),flush=True)
if __name__=='__main__':main()
