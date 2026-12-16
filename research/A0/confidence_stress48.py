from erasure48 import decode, enc
import numpy as np, cv2 as cv, hashlib,json
pal=np.array([(r,g,b) for r in (32,96,160,224) for g in (32,96,160,224) for b in (32,224)],float)
for seed in range(94604,94608):
 rng=np.random.default_rng(seed); p=rng.bytes(191); c=enc(p+hashlib.sha256(p).digest()); bits=np.unpackbits(np.frombuffer(c,np.uint8)); idx=bits.reshape(-1,5)@np.array([16,8,4,2,1]); img=pal[idx].reshape(17,24,3); img=np.repeat(np.repeat(img,8,0),8,1)
 for noise in (60,80,100):
  im=np.clip(img+rng.normal(0,noise,img.shape),0,255); im=cv.GaussianBlur(im,(5,5),1.0); v=im[4::8,4::8].reshape(-1,3); d=((v[:,None]-pal)**2).sum(2); order=np.argsort(d,axis=1); out=np.packbits(((order[:,0,None]>>np.arange(4,-1,-1))&1).ravel()).tobytes(); margin=d[np.arange(len(v)),order[:,1]]-d[np.arange(len(v)),order[:,0]]; score=np.repeat(margin,5).reshape(-1,8).min(1); rank=np.argsort(score); errors=np.frombuffer(out,np.uint8)!=np.frombuffer(c,np.uint8)
  for s in (0,8,16,24):
   er=rank[:s].tolist(); hits=int(errors[er].sum()); bound=2*(int(errors.sum())-hits)+s
   try: f=decode(out,er); ok=hashlib.sha256(f[:191]).digest()==f[191:223]; assert not ok or f==c
   except ValueError:ok=False
   assert bound>32 or ok
   print(json.dumps([seed,noise,s,int(errors.sum()),hits,bound,ok]))
