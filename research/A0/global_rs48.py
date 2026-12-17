from erasure48 import decode, enc
import hashlib,itertools,math,random,json

def search(groups,budget,complete):
 if len(groups)!=75 or any(any(type(x)!=bytes or len(x)!=223 for x in g) for g in groups):raise ValueError('shape')
 groups=[list(dict.fromkeys(g)) for g in groups]; total=math.prod(map(len,groups)); seen=set(); tried=0
 for combo in itertools.islice(itertools.product(*groups),budget):
  tried+=1; f=b''.join(combo)
  if hashlib.sha256(f[:-32]).digest()==f[-32:]:seen.add(f[:-32])
  if len(seen)>1:return 'AMBIGUOUS',tried,total
 return ('SEARCH_INCOMPLETE' if not complete or tried<total else 'VERIFIED' if seen else 'NO_VALID_PAYLOAD'),tried,total

for seed in (95500,95501):
 r=random.Random(seed); p=r.randbytes(16693); f=p+hashlib.sha256(p).digest(); blocks=[enc(f[i:i+223]) for i in range(0,len(f),223)]
 for errors in (0,16,20,24,32,33):
  c=bytearray(blocks[-1]); pos=r.sample(range(255),errors)
  for i in pos:c[i]^=r.randrange(1,256)
  rank=pos+r.sample([i for i in range(255) if i not in pos],255-errors)
  candidates=[]
  for s in (0,12,16,20,24,32):
   try:candidates.append(decode(c,rank[:s])[:223])
   except ValueError:pass
  groups=[[x[:223]] for x in blocks[:-1]]+[candidates]
  for budget,complete in ((0,True),(1,True),(8,False),(8,True)):
   status,tried,total=search(groups,budget,complete)
   assert status!='VERIFIED' or errors<=32
   if budget==8 and complete:assert status==('VERIFIED' if errors<=32 else 'NO_VALID_PAYLOAD')
   if not complete:assert status=='SEARCH_INCOMPLETE'
   print(json.dumps([seed,errors,budget,complete,status,tried,total]))
