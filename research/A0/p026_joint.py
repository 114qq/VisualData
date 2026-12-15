from p026_classifier import sample,c,product,np,cv2,hashlib,json,Path

def recover(v,mu,W,mode):
 d=v[:,None]-mu; d=np.einsum('nki,ij,nkj->nk',d,W,d); labels=(np.arange(32)[:,None]>>np.arange(4,-1,-1))&1
 obs=np.packbits(labels[d.argmin(1)].ravel()); j=len(obs)//255
 if mode=='bit': q=np.stack([abs(d[:,labels[:,k]==0].min(1)-d[:,labels[:,k]==1].min(1)) for k in range(5)],1).ravel()
 else:
  ds=np.sort(d,axis=1); q=np.repeat(ds[:,1]-ds[:,0],5)
 q=q.reshape(-1,8).min(1); blocks=[]
 for i in range(j):
  rank=np.argsort(q[i::j],kind='stable'); block=bytes(obs[i::j])
  for s in ((0,) if mode=='hard' else (0,4,8,12,16,24,32)):
   try: blocks.append(c.dec(block,32,rank[:s])[:223]);break
   except ValueError:pass
  else:return None
 f=b''.join(blocks)
 return f[:-32] if hashlib.sha256(f[:-32]).digest()==f[-32:] else None

def main():
 p=np.array(list(product(range(44,213,24),(112,144),(112,144))),np.uint8); c.P=cv2.cvtColor(p.reshape(-1,1,3),cv2.COLOR_YCrCb2RGB).reshape(-1,3).astype(float)
 rows=[]
 for o in (0,3,7):
  train=[sample(96,s,o) for s in (38001,38002)]; v=np.concatenate([t[0] for t in train]); y=np.concatenate([t[1] for t in train]); mu=np.array([v[y==k].mean(0) for k in range(32)]); W=np.linalg.inv(np.cov((v-mu[y]).T)+np.eye(3))
  for g in (96,192):
   v,_,_,raw=sample(g,40001+g,o)
   for mode in ('hard','symbol','bit'):
    out=recover(v,mu,W,mode); row=[g,o,mode,out==raw,out is not None]; rows.append(row); print(row,flush=True)
 Path(__file__).with_name('joint-results.json').write_text(json.dumps(rows))
if __name__=='__main__':main()
