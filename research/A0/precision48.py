from erasure48 import decode, enc
import random, json
for seed in range(94400,94404):
 r=random.Random(seed); c=enc(r.randbytes(223))
 for errors in (20,24):
  pos=r.sample(range(255),errors); bad=bytearray(c)
  for i in pos: bad[i]^=r.randrange(1,256)
  for hits in (10,12,14,16,18,20):
   er=pos[:hits]+r.sample([i for i in range(255) if i not in pos],20-hits)
   bound=2*(errors-hits)+20
   try: ok=decode(bad,er)==c
   except ValueError: ok=False
   assert bound>32 or ok
   print(json.dumps([seed,errors,hits,bound,ok]))
