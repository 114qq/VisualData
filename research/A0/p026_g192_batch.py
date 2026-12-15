try: from p026_phaseclassifier import *
except ImportError: from phaseclassifier import *
import sys,time

def main():
 p=np.array(list(product(range(44,213,24),(112,144),(112,144))),np.uint8); c.P=cv2.cvtColor(p.reshape(-1,1,3),cv2.COLOR_YCrCb2RGB).reshape(-1,3).astype(float)
 models=[]
 for y,x in [(0,0),(3,3),(5,5),(5,11),(7,2),(15,15)]:
  t=[sample(96,s,y,x) for s in (43001,43002)]; v=np.concatenate([a[0] for a in t]); lab=np.concatenate([a[1] for a in t]); mu=np.array([v[lab==k].mean(0) for k in range(32)]); cov=np.cov((v-mu[lab]).T)+np.eye(3); models.append((mu,np.linalg.inv(cov),np.linalg.slogdet(cov)[1]))
 path=Path(__file__).with_name('g192-batch.jsonl'); done={(r['y'],r['x']) for r in map(json.loads,path.read_text().splitlines())} if path.exists() else set()
 def decode(pred):
  obs=np.packbits(((pred[:,None]>>np.arange(4,-1,-1))&1).ravel()); j=len(obs)//255
  try:
   f=b''.join(c.dec(bytes(obs[i::j]),32)[:223] for i in range(j)); return f[:-32] if hashlib.sha256(f[:-32]).digest()==f[-32:] else None
  except ValueError:return None
 for y,x in list(product(range(16),repeat=2))[int(sys.argv[1]):int(sys.argv[2])]:
  if (y,x) in done:continue
  v,_,_,raw=sample(192,48193,y,x); start=time.perf_counter(); base=decode(((v[:,None]-c.P)**2).sum(2).argmin(1)); cand=[]
  for mu,W,ld in models:
   d=v[:,None]-mu; d=np.einsum('nki,ij,nkj->nk',d,W,d); cand.append((float(d.min(1).mean()+ld),d.argmin(1)))
  auto=None
  for k,(_,pred) in enumerate(sorted(cand,key=lambda a:a[0]),1):
   auto=decode(pred)
   if auto is not None:break
  hybrid=auto if auto is not None else base
  row=dict(y=y,x=x,base=base==raw,auto=auto==raw,hybrid=hybrid==raw,wrong=any(z is not None and z!=raw for z in (base,auto,hybrid)),attempts=k if auto is not None else 7,seconds=round(time.perf_counter()-start,6))
  with path.open('a') as f:f.write(json.dumps(row)+'\n')
  print(row,flush=True)
if __name__=='__main__':main()
