import hashlib,itertools,json,random,math

def search(groups,budget):
 if type(budget) is not int or budget<0: raise ValueError('budget')
 groups=[list(dict.fromkeys(g)) for g in groups]
 total=math.prod(map(len,groups)); seen=set(); tried=0
 for combo in itertools.islice(itertools.product(*groups),budget):
  tried+=1; f=b''.join(combo)
  if len(f)==16725 and hashlib.sha256(f[:-32]).digest()==f[-32:]: seen.add(f[:-32])
  if len(seen)>1:return 'AMBIGUOUS',tried,total
 return ('SEARCH_INCOMPLETE' if tried<total else 'VERIFIED' if seen else 'NO_VALID_PAYLOAD'),tried,total

for seed in range(95400,95402):
 r=random.Random(seed); p=r.randbytes(16693); q=r.randbytes(16693)
 # Two valid frames differing only in final block, to test ambiguity.
 q=p[:-191]+q[-191:]
 def blocks(p):
  f=p+hashlib.sha256(p).digest();return [f[i:i+223] for i in range(0,len(f),223)]
 a=blocks(p); b=blocks(q); wrong=bytes(223)
 for case in ('clean','duplicate','late','missing','ambiguous','invalid'):
  g=[[x] for x in a]
  if case=='duplicate':g[-1]=[a[-1],a[-1]]
  if case=='late':g[-1]=[wrong,a[-1]]
  if case=='missing':g[-1]=[]
  if case=='ambiguous':g[-1]=[a[-1],b[-1]]
  if case=='invalid':g[-1]=[wrong]
  expected={'clean':'VERIFIED','duplicate':'VERIFIED','late':'VERIFIED','missing':'NO_VALID_PAYLOAD','ambiguous':'AMBIGUOUS','invalid':'NO_VALID_PAYLOAD'}[case]
  for budget in (0,1,2,4):
   status,tried,total=search(g,budget)
   assert status==('SEARCH_INCOMPLETE' if budget<total else expected)
   print(json.dumps([seed,case,budget,status,tried,total]))
