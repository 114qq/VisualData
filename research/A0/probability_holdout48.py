from erasure48 import enc,decode
import numpy as np,json
for seed in range(97700,97712):
 r=np.random.default_rng(seed); c=enc(r.bytes(223)); sigma=.42 if seed%2==0 else .44
 bits=np.unpackbits(np.frombuffer(c,np.uint8)); y=bits.astype(float)*2-1+r.normal(0,sigma,len(bits)); z=np.packbits(y>0).tobytes()
 a=np.abs(y).reshape(-1,8); p=1/(1+np.exp(2*a/sigma**2))
 for name,q in [('min',-a.min(1)),('sum',p.sum(1)),('union',1-np.prod(1-p,axis=1)),('mean',-a.mean(1))]:
  rank=np.argsort(-q).tolist(); pool=set()
  for n in (0,8,12,16,20,24,28,32):
   try:pool.add(decode(z,rank[:n]))
   except ValueError:pass
  print(json.dumps([seed,name,sum(x!=v for x,v in zip(c,z)),len(pool),int(c in pool)]),flush=True)
