from joint48 import enc
from rs_actual import E,m,inv,ev,syn,bm
import random,json,hashlib

def decode(c,erasures,r=32):
 n=len(c); s=syn(c,r); t=s[:]
 for i in erasures:
  x=E[n-1-i]; t=[t[j+1]^m(x,t[j]) for j in range(len(t)-1)]
 loc=bm(t); k=len(loc)-1
 if 2*k+len(erasures)>r: raise ValueError('radius')
 pos=[i for i in range(n) if ev(loc,inv(E[n-1-i]))==0]
 if len(pos)!=k or set(pos)&set(erasures):raise ValueError('roots')
 pos+=erasures; k=len(pos)
 A=[[E[((n-1-i)*j)%255] for i in pos]+[s[j]] for j in range(k)]
 for j in range(k):
  p=next((i for i in range(j,k) if A[i][j]),None)
  if p is None:raise ValueError('singular')
  A[j],A[p]=A[p],A[j]; z=inv(A[j][j]); A[j]=[m(x,z) for x in A[j]]
  for i in range(k):
   if i!=j:
    z=A[i][j]; A[i]=[x^m(z,y) for x,y in zip(A[i],A[j])]
 out=bytearray(c)
 for i,row in zip(pos,A):out[i]^=row[-1]
 if any(syn(out,r)):raise ValueError('syndrome')
 return bytes(out)

if __name__=='__main__':
 for seed in range(94300,94304):
  rng=random.Random(seed); p=rng.randbytes(191); f=p+hashlib.sha256(p).digest(); c=enc(f)
  for errors in (16,20,24,32):
   positions=rng.sample(range(255),errors); bad=bytearray(c)
   for i in positions:bad[i]^=rng.randrange(1,256)
   for mode in ('none','oracle','half_false'):
    er=[] if mode=='none' else positions[:] if mode=='oracle' else positions[:errors//2]+rng.sample([i for i in range(255) if i not in positions],errors-errors//2)
    bound=2*len(set(positions)-set(er))+len(er)
    try: out=decode(bad,er); valid=out==c
    except ValueError:valid=False
    assert bound>32 or valid
    print(json.dumps(dict(seed=seed,errors=errors,mode=mode,bound=bound,valid=valid)))
