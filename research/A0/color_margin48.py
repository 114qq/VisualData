from erasure48 import enc,decode
import numpy as np, cv2 as cv, json
bits5=(np.arange(32)[:,None]>>np.arange(4,-1,-1))&1
for mode in ('RGB','YCC'):
 pal=np.array([(r,g,b) for r in (32,96,160,224) for g in (32,96,160,224) for b in (32,224)],float) if mode=='RGB' else cv.cvtColor(np.array([(y,c,d) for y in range(44,213,24) for c in (112,144) for d in (112,144)],np.uint8).reshape(-1,1,3),cv.COLOR_YCrCb2RGB).reshape(-1,3).astype(float)
 for seed in (97900,97901):
  rng=np.random.default_rng(seed); c=enc(rng.bytes(223)); idx=np.unpackbits(np.frombuffer(c,np.uint8)).reshape(-1,5)@np.array([16,8,4,2,1]); img=np.repeat(np.repeat(pal[idx].reshape(17,24,3),8,0),8,1)
  for noise in ((65,70,75) if mode=='RGB' else (42,44,46)):
   im=cv.GaussianBlur(np.clip(img+rng.normal(0,noise,img.shape),0,255),(5,5),1.0); k=6 if mode=='RGB' else 4; v=sum(im[y::8,x::8].reshape(-1,3) for y in range((8-k)//2,(8+k)//2) for x in range((8-k)//2,(8+k)//2))/k**2
   d=((v[:,None]-pal)**2).sum(2); hard=bits5[d.argmin(1)]; z=np.packbits(hard.ravel()).tobytes(); var=max(1,float(np.median(d.min(1))/2.366)); margin=np.stack([np.abs(d[:,bits5[:,j]==0].min(1)-d[:,bits5[:,j]==1].min(1)) for j in range(5)],1).reshape(-1,8)
   for name,scale in [('margin',0),('prob_half',.5),('prob',1),('prob_double',2)]:
    if scale==0:q=-margin.min(1)
    else:
     w=np.exp(-(d-d.min(1)[:,None])/(2*var*scale)); w/=w.sum(1)[:,None]; q=np.where(hard==1,1-w@bits5,w@bits5).reshape(-1,8).max(1)
    rank=np.argsort(-q).tolist(); pool=set()
    for n in (0,8,12,16,20,24,28,32):
     try:pool.add(decode(z,rank[:n]))
     except ValueError:pass
    print(json.dumps([mode,seed,noise,name,sum(a!=b for a,b in zip(c,z)),len(pool),int(c in pool)]),flush=True)
