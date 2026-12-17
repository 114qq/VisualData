from erasure48 import enc,decode
import numpy as np,json,itertools
for seed in range(97400,97412):
 rng=np.random.default_rng(seed); c=enc(rng.bytes(223)); bits=np.unpackbits(np.frombuffer(c,np.uint8)); y=bits.astype(float)*2-1+rng.normal(0,.43 if seed%2==0 else .46,len(bits)); hard=y>0; z=np.packbits(hard).tobytes(); rank=np.argsort(np.abs(y).reshape(-1,8).min(1)).tolist(); weak=np.argsort(np.abs(y))[:8]; pool=set(); calls=0
 patterns=[()]+[(int(i),) for i in weak]+list(itertools.combinations(map(int,weak),2))
 for budget in (1,9,17,37):
  while calls<budget*3:
   pattern=patterns[calls//3]; n=(0,12,20)[calls%3]; calls+=1; h=hard.copy(); h[list(pattern)]=~h[list(pattern)]
   try:pool.add(decode(np.packbits(h).tobytes(),rank[:n]))
   except ValueError:pass
  ordered=sorted(pool,key=lambda v:(float(np.sum((y-(np.unpackbits(np.frombuffer(v,np.uint8)).astype(float)*2-1))**2)),v))
  print(json.dumps([seed,budget,sum(a!=b for a,b in zip(c,z)),len(pool),int(c in pool),int(bool(ordered) and ordered[0]==c),calls]),flush=True)
