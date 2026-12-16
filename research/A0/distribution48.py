from joint48 import enc, dec
import hashlib, json, random
J=75; N=223*J-32
for seed in range(94200,94204):
 rng=random.Random(seed); p=rng.randbytes(N); f=p+hashlib.sha256(p).digest()
 blocks=[enc(f[i:i+223]) for i in range(0,len(f),223)]
 stream=bytes(x for row in zip(*blocks) for x in row)
 for count in (16,17,600,1200):
  for mode in ('burst','random','concentrated'):
   positions=list(range(count)) if mode=='burst' else rng.sample(range(len(stream)),count) if mode=='random' else sorted(range(len(stream)),key=lambda i:(i%J,i//J))[:count]
   c=bytearray(stream); loads=[0]*J
   for i in positions:c[i]^=rng.randrange(1,256); loads[i%J]+=1
   out=[]; failed=0
   for k in range(J):
    try:out.append(dec(bytes(c[k::J]))[:223])
    except ValueError:failed+=1
   data=b''.join(out); valid=not failed and hashlib.sha256(data[:N]).digest()==data[N:]
   assert not valid or data==f
   assert max(loads)>16 or valid
   print(json.dumps(dict(seed=seed,count=count,mode=mode,max_load=max(loads),overloaded=sum(x>16 for x in loads),failed=failed,valid=valid)),flush=True)
