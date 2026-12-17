from dynamic48 import Dynamic
from erasure48 import enc,decode
import random,hashlib,json
for seed in range(96300,96308):
 r=random.Random(seed);p=r.randbytes(16693);f=p+hashlib.sha256(p).digest();base=[enc(f[i:i+223]) for i in range(0,len(f),223)]
 for errors in (0,16,20,24,32,33):
  blocks=list(base);rank=r.sample(range(255),255);c=bytearray(blocks[-1])
  for i in rank[:errors]:c[i]^=r.randrange(1,256)
  blocks[-1]=bytes(c);g=[[x[:223]] for x in base[:-1]]+[[]];d=Dynamic();attempts=0
  for s in (0,12,16,20,24,32):
   attempts+=1
   try:
    v=decode(blocks[-1],rank[:s])[:223]
    if v not in g[-1]:g[-1].append(v)
   except ValueError:pass
   d.extend(g,s==32);status=d.advance(1)
  status=d.advance(64);assert d.valid<= {p};assert status==('VERIFIED' if errors<=32 else 'NO_VALID_PAYLOAD');assert d.tried==len(g[-1])
  print(json.dumps([seed,errors,attempts,d.tried,status,len(d.valid)]))
