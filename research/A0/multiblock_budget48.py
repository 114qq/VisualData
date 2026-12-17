from erasure48 import decode, enc
import hashlib,itertools,math,random,json

def search(groups,budget,complete):
 if type(budget) is not int or budget<0 or type(complete) is not bool: raise ValueError('budget')
 if len(groups)!=75 or any(any(type(x)!=bytes or len(x)!=223 for x in g) for g in groups): raise ValueError('shape')
 total=math.prod(map(len,groups)); seen=set(); tried=0
 for combo in itertools.islice(itertools.product(*groups),budget):
  tried+=1; f=b''.join(combo)
  if hashlib.sha256(f[:-32]).digest()==f[-32:]: seen.add(f[:-32])
  if len(seen)>1:return 'AMBIGUOUS',tried,total,seen
 return ('SEARCH_INCOMPLETE' if not complete or tried<total else 'VERIFIED' if seen else 'NO_VALID_PAYLOAD'),tried,total,seen

def generate(blocks,ranks,budget):
 if type(budget) is not int or budget<0:raise ValueError('budget')
 groups=[[] for _ in blocks]; attempts=0
 for s in (0,12,16,20,24,32):
  for i,c in enumerate(blocks):
   if attempts==budget:return groups,attempts,False
   attempts+=1
   try:
    v=decode(c,ranks[i][:s])[:223]
    if v not in groups[i]:groups[i].append(v)
   except ValueError:pass
 return groups,attempts,True

if __name__=='__main__':
 for seed in (95600,95601):
  r=random.Random(seed); p=r.randbytes(16693); f=p+hashlib.sha256(p).digest(); original=[enc(f[i:i+223]) for i in range(0,len(f),223)]
  for n,e in ((2,16),(2,20),(2,24),(4,16),(4,20),(4,24)):
   blocks=list(original); ranks=[]
   for i,c in enumerate(blocks):
    pos=set(r.sample(range(255),e)) if i<n else set(); c=bytearray(c)
    for j in sorted(pos):c[j]^=r.randrange(1,256)
    blocks[i]=bytes(c); ranks.append(sorted(range(255),key=lambda j:r.random()-(0.85 if j in pos else 0)))
   cache={gb:generate(blocks,ranks,gb) for gb in (75,450)}
   for gb,sb in ((75,64),(450,0),(450,1),(450,64)):
    g,a,complete=cache[gb]; status,t,total,seen=search(g,sb,complete)
    assert all(x==p for x in seen)
    assert status!='VERIFIED' or complete and t==total and seen=={p}
    assert complete or status=='SEARCH_INCOMPLETE'
    print(json.dumps([seed,n,e,gb,sb,status,a,t,total,len(seen)]),flush=True)
