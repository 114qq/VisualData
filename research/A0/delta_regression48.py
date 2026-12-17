from stage_delta48 import search
import hashlib,itertools,json,random
for seed in range(96000,96008):
 r=random.Random(seed); p=r.randbytes(16693); q=p[:-1]+bytes([p[-1]^1])
 def chunks(p):
  f=p+hashlib.sha256(p).digest();return [[f[i:i+223]] for i in range(0,len(f),223)]
 a=chunks(p); b=chunks(q)
 for case in range(6):
  g=[x[:] for x in a]; h=[x[:] for x in a]; j=[x[:] for x in a]
  if case==0:g[0]=[];h[0]=[]
  if case==1:j[-1]+=b[-1]
  if case==2:j[0]+=[bytes(223),bytes(223)]
  if case==3:g[0]=h[0]=j[0]=[]
  if case==4:j[0]=[]
  if case==5:j[0]=[b'x']
  if case>=4:
   try:search([g,h,j],64,True)
   except ValueError:status='REJECTED'
   else:raise AssertionError(case)
  else:
   valid=set(); total=0
   for combo in itertools.product(*(list(dict.fromkeys(x)) for x in j)):
    total+=1;f=b''.join(combo)
    if hashlib.sha256(f[:-32]).digest()==f[-32:]:valid.add(f[:-32])
   expected='AMBIGUOUS' if len(valid)>1 else 'VERIFIED' if valid else 'NO_VALID_PAYLOAD'
   status,t,n=search([g,h,j],64,True)
   assert (status,t,n)==(expected,total,len(valid))
  print(json.dumps([seed,case,status]))
