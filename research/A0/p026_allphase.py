try: from p026_phaseclassifier import *
except ImportError: from phaseclassifier import *

def main():
 p=np.array(list(product(range(44,213,24),(112,144),(112,144))),np.uint8); c.P=cv2.cvtColor(p.reshape(-1,1,3),cv2.COLOR_YCrCb2RGB).reshape(-1,3).astype(float)
 phases=[(0,0),(3,3),(5,5),(5,11),(7,2),(15,15)]; models=[]; rows=[]
 for y,x in phases:
  t=[sample(96,s,y,x) for s in (43001,43002)]; v=np.concatenate([a[0] for a in t]); lab=np.concatenate([a[1] for a in t]); mu=np.array([v[lab==k].mean(0) for k in range(32)]); cov=np.cov((v-mu[lab]).T)+np.eye(3); models.append((y,x,mu,np.linalg.inv(cov),np.linalg.slogdet(cov)[1]))
 def recover(v):
  candidates=[]
  for y,x,mu,W,ld in models:
   d=v[:,None]-mu; d=np.einsum('nki,ij,nkj->nk',d,W,d); candidates.append((float(d.min(1).mean()+ld),y,x,d.argmin(1)))
  candidates.sort(key=lambda a:a[0]); ranking=[[a[1],a[2]] for a in candidates]
  for k,(_,y,x,pred) in enumerate(candidates,1):
   obs=np.packbits(((pred[:,None]>>np.arange(4,-1,-1))&1).ravel()); j=len(obs)//255
   try:
    f=b''.join(c.dec(bytes(obs[i::j]),32)[:223] for i in range(j))
    if hashlib.sha256(f[:-32]).digest()==f[-32:]:return f[:-32],ranking,k
   except ValueError:pass
  return None,ranking,len(candidates)
 for g in (96,):
  for y,x in product(range(16),repeat=2):
   v,_,_,raw=sample(g,46001+g,y,x); basepred=((v[:,None]-c.P)**2).sum(2).argmin(1); obs=np.packbits(((basepred[:,None]>>np.arange(4,-1,-1))&1).ravel()); j=len(obs)//255; base=False
   try: base=b"".join(c.dec(bytes(obs[i::j]),32)[:223] for i in range(j))==raw+hashlib.sha256(raw).digest()
   except ValueError: pass
   out,ranking,k=recover(v); row=[g,y,x,ranking,k,out is not None,out==raw,base];rows.append(row);print(row,flush=True)
 Path(__file__).with_name('allphase-results.json').write_text(json.dumps(rows))
if __name__=='__main__':main()
