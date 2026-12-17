from erasure48 import decode, enc
import numpy as np, cv2 as cv, hashlib,json
bits5=(np.arange(32)[:,None]>>np.arange(4,-1,-1))&1
for mode in ('RGB','YCC'):
 pal=np.array([(r,g,b) for r in (32,96,160,224) for g in (32,96,160,224) for b in (32,224)],float) if mode=='RGB' else cv.cvtColor(np.array([(y,c,d) for y in range(44,213,24) for c in (112,144) for d in (112,144)],np.uint8).reshape(-1,1,3),cv.COLOR_YCrCb2RGB).reshape(-1,3).astype(float)
 for seed in (95300,95301):
  rng=np.random.default_rng(seed); p=rng.bytes(16693); f=p+hashlib.sha256(p).digest(); stream=np.array([list(enc(f[i:i+223])) for i in range(0,len(f),223)],np.uint8).T.ravel(); idx=np.unpackbits(stream).reshape(-1,5)@np.array([16,8,4,2,1]); img=np.repeat(np.repeat(pal[idx].reshape(170,180,3),8,0),8,1)
  for noise in ((40,45,50) if mode=='RGB' else (28,32,36)):
   im=cv.GaussianBlur(np.clip(img+rng.normal(0,noise,img.shape),0,255),(5,5),1.0); v=im[4::8,4::8].reshape(-1,3); d=((v[:,None]-pal)**2).sum(2); hard=bits5[d.argmin(1)]; out=np.packbits(hard.ravel()); margin=np.stack([np.abs(d[:,bits5[:,k]==0].min(1)-d[:,bits5[:,k]==1].min(1)) for k in range(5)],1).ravel(); votes=np.stack([bits5[((im[y::8,x::8].reshape(-1,3)[:,None]-pal)**2).sum(2).argmin(1)] for y,x in ((3,3),(3,5),(5,3),(5,5))]); score=(margin*(0.1+(votes==hard).mean(0).ravel())).reshape(-1,8).min(1)
   for policy,counts in [('base',(0,)),('fixed',(16,)),('short',(0,12,16,20)),('wide',(0,12,16,20,8,24,28,32))]:
    blocks=[]; failed=0; attempts=0
    for b in range(75):
     rank=np.argsort(score[b::75]); c=out[b::75].tobytes(); recovered=None
     for s in counts:
      attempts+=1
      try: recovered=decode(c,rank[:s].tolist())[:223]; break
      except ValueError: pass
     if recovered is None:failed+=1
     else:blocks.append(recovered)
    frame=b''.join(blocks); ok=not failed and hashlib.sha256(frame[:-32]).digest()==frame[-32:]; assert not ok or frame==f
    print(json.dumps([mode,seed,noise,policy,failed,attempts,bool(ok)]),flush=True)
