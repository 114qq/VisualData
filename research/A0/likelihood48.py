from erasure48 import enc,decode
import random,json
for seed in range(97100,97112):
 r=random.Random(seed); c=enc(r.randbytes(223)); bad=set(r.sample(range(255),20)); z=bytearray(c)
 for i in sorted(bad):z[i]^=r.randrange(1,256)
 q=[r.random()-(0.65 if i in bad else 0) for i in range(255)]; rank=sorted(range(255),key=q.__getitem__)
 pool=set()
 for stage,counts in enumerate(((0,12),(16,20),(24,28),(30,32))):
  for n in counts:
   try:pool.add(decode(z,rank[:n]))
   except ValueError:pass
  ordered=sorted(pool,key=lambda v:(sum(max(0.01,q[i]+0.7) for i in range(255) if v[i]!=z[i]),v))
  print(json.dumps([seed,stage,len(pool),int(c in pool),int(bool(ordered) and ordered[0]==c)]))
