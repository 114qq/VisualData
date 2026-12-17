from erasure48 import enc,decode
import numpy as np,json,itertools
for seed in range(97500,97512):
 r=np.random.default_rng(seed); c=enc(r.bytes(223)); bits=np.unpackbits(np.frombuffer(c,np.uint8)); y=bits.astype(float)*2-1+r.normal(0,.40 if seed%2==0 else .43,len(bits)); h=y>0; z=np.packbits(h).tobytes(); rank=np.argsort(np.abs(y).reshape(-1,8).min(1)).tolist(); weak=list(map(int,np.argsort(np.abs(y))[:8])); patterns=[()]+[(i,) for i in weak]+list(itertools.combinations(weak,2)); weighted=sorted(patterns,key=lambda p:sum(abs(y[i]) for i in p));
 for name in ('erase','single','chase','weighted'):
  pool=set(); calls=0
  for j in range(27):
   if name=='erase': p=(); n=j
   else: p=(weighted if name=='weighted' else patterns)[j//3]; n=(0,12,20)[j%3]
   if name=='single': p=patterns[j//3]; n=(4,16,24)[j%3]
   v=h.copy(); v[list(p)]=~v[list(p)]; calls+=1
   try:pool.add(decode(np.packbits(v).tobytes(),rank[:n]))
   except ValueError:pass
  ordered=sorted(pool,key=lambda v:(float(np.sum((y-(np.unpackbits(np.frombuffer(v,np.uint8)).astype(float)*2-1))**2)),v))
  print(json.dumps([seed,name,sum(a!=b for a,b in zip(c,z)),len(pool),int(c in pool),int(bool(ordered) and ordered[0]==c),calls]),flush=True)
