from erasure48 import decode, enc
import numpy as np, cv2 as cv, hashlib,json
pal=cv.cvtColor(np.array([(y,c,d) for y in range(44,213,24) for c in (112,144) for d in (112,144)],np.uint8).reshape(-1,1,3),cv.COLOR_YCrCb2RGB).reshape(-1,3).astype(float)
bits5=(np.arange(32)[:,None]>>np.arange(4,-1,-1))&1
for seed in range(95000,95004):
 rng=np.random.default_rng(seed); p=rng.bytes(191); c=enc(p+hashlib.sha256(p).digest()); idx=np.unpackbits(np.frombuffer(c,np.uint8)).reshape(-1,5)@np.array([16,8,4,2,1]); img=np.repeat(np.repeat(pal[idx].reshape(17,24,3),8,0),8,1)
 for noise in (12,16,20):
  im=cv.GaussianBlur(np.clip(img+rng.normal(0,noise,img.shape),0,255),(5,5),1.0)
  v=im[4::8,4::8].reshape(-1,3); d=((v[:,None]-pal)**2).sum(2); order=np.argsort(d,axis=1); hard=bits5[order[:,0]]; out=np.packbits(hard.ravel()).tobytes(); errors=np.frombuffer(out,np.uint8)!=np.frombuffer(c,np.uint8)
  margin=np.repeat(d[np.arange(len(v)),order[:,1]]-d[np.arange(len(v)),order[:,0]],5)
  bitmargin=np.stack([np.abs(d[:,bits5[:,k]==0].min(1)-d[:,bits5[:,k]==1].min(1)) for k in range(5)],1).ravel()
  samples=np.stack([im[y::8,x::8].reshape(-1,3) for y,x in ((3,3),(3,5),(5,3),(5,5))]); votes=bits5[((samples[:,:,None]-pal)**2).sum(3).argmin(2)]; stability=(votes==hard).mean(0).ravel()
  for mode,score,s in [('baseline',margin,0),('symbol',margin,16),('bit',bitmargin,16),('joint',bitmargin*(0.1+stability),16)]:
   er=np.argsort(score.reshape(-1,8).min(1))[:s].tolist(); hits=int(errors[er].sum()); bound=2*(int(errors.sum())-hits)+s
   try: f=decode(out,er); ok=hashlib.sha256(f[:191]).digest()==f[191:223]; assert not ok or f==c
   except ValueError:ok=False
   assert bound>32 or ok
   print(json.dumps([seed,noise,mode,int(errors.sum()),hits,ok]))
