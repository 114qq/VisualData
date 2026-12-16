from erasure48 import decode, enc
import random,json,hashlib

def checked(c,er):
 if len(c)!=255 or len(er)>32 or any(type(i) is not int or not 0<=i<255 for i in er) or len(set(er))!=len(er): raise ValueError('input')
 return decode(c,er)

for seed in range(94500,94504):
 r=random.Random(seed); p=r.randbytes(191); c=enc(p+hashlib.sha256(p).digest())
 for errors in (20,24):
  pos=r.sample(range(255),errors); bad=bytearray(c)
  for i in pos:bad[i]^=r.randrange(1,256)
  ranking=sorted(range(255),key=lambda i:r.random()-(0.8 if i in pos else 0))
  for s in (0,8,16,20,24,32):
   er=ranking[:s]; hits=len(set(er)&set(pos)); bound=2*(errors-hits)+s
   try:
    out=checked(bad,er); ok=hashlib.sha256(out[:191]).digest()==out[191:223]
    assert not ok or out==c
   except ValueError:ok=False
   assert bound>32 or ok
   print(json.dumps([seed,errors,s,hits,bound,ok]))
for er in ([-1],[255],[1,1],[True],[1.5],list(range(33))):
 try:checked(c,er)
 except ValueError:continue
 raise AssertionError(er)
