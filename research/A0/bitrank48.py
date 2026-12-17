from erasure48 import enc,decode
import numpy as np,json
for seed in range(97300,97312):
 rng=np.random.default_rng(seed); c=enc(rng.bytes(223)); bits=np.unpackbits(np.frombuffer(c,np.uint8)); y=(bits.astype(float)*2-1)+rng.normal(0,0.43 if seed%2==0 else 0.49,len(bits)); z=np.packbits(y>0).tobytes(); q=np.abs(y).reshape(-1,8).min(1); rank=np.argsort(q).tolist(); pool=set(); calls=0
 for stage,counts in enumerate(((0,12),(16,20),(24,28),(30,32))):
  for n in counts:
   calls+=1
   try:pool.add(decode(z,rank[:n]))
   except ValueError:pass
  ordered=sorted(pool,key=lambda v:(float(np.sum((y-(np.unpackbits(np.frombuffer(v,np.uint8)).astype(float)*2-1))**2)),v))
  print(json.dumps([seed,stage,sum(a!=b for a,b in zip(c,z)),len(pool),int(c in pool),int(bool(ordered) and ordered[0]==c),calls]))
