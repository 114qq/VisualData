from erasure48 import enc,decode
import numpy as np, cv2 as cv, json
for seed in range(97200,97212):
 r=np.random.default_rng(seed); c=enc(r.bytes(223)); truth=np.unpackbits(np.frombuffer(c,dtype=np.uint8)); mode=seed%2
 pal=np.array([(32,32,32),(224,224,224)] if mode==0 else [(96,96,96),(160,160,160)],float)
 img=np.repeat(np.repeat(pal[truth].reshape(40,51,3),4,0),4,1)
 im=cv.GaussianBlur(np.clip(img+r.normal(0,150 if mode==0 else 100,img.shape),0,255),(5,5),1.0)
 v=im[1::4,1::4].reshape(-1,3); d=((v[:,None]-pal)**2).sum(2); z=np.packbits(d.argmin(1)).tobytes(); q=np.abs(d[:,0]-d[:,1]); rank=np.argsort(q.reshape(-1,8).min(1)).tolist(); pool=set()
 for stage,counts in enumerate(((0,12),(16,20),(24,28),(30,32))):
  for n in counts:
   try:pool.add(decode(z,rank[:n]))
   except ValueError:pass
  ordered=sorted(pool,key=lambda b:(float(d[np.arange(2040),np.unpackbits(np.frombuffer(b,dtype=np.uint8))].sum()),b))
  print(json.dumps([seed,stage,sum(a!=b for a,b in zip(z,c)),len(pool),int(c in pool),int(bool(ordered) and ordered[0]==c)]))
