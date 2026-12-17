import itertools,hashlib,math,json

def search(snapshots,budget,complete):
 if type(budget) is not int or budget<0 or type(complete) is not bool or len(snapshots)!=3:raise ValueError('input')
 old=[[] for _ in range(75)]; normalized=[]
 for groups in snapshots:
  if len(groups)!=75 or any(type(x)!=bytes or len(x)!=223 for g in groups for x in g):raise ValueError('shape')
  groups=[list(dict.fromkeys(g)) for g in groups]
  if any(not set(a)<=set(b) for a,b in zip(old,groups)):raise ValueError('monotonic')
  normalized.append(groups);old=groups
 old=[[] for _ in range(75)]; tried=0;valid=set()
 for groups in normalized:
  for i in range(75):
   delta=[x for x in groups[i] if x not in old[i]]
   for combo in itertools.product(*(old[:i]+[delta]+groups[i+1:])):
    if tried==budget:return 'SEARCH_INCOMPLETE',tried,len(valid)
    tried+=1;f=b''.join(combo)
    if hashlib.sha256(f[:-32]).digest()==f[-32:]:valid.add(f[:-32])
    if len(valid)>1:return 'AMBIGUOUS',tried,len(valid)
  old=groups
 assert tried==math.prod(map(len,old))
 return ('SEARCH_INCOMPLETE' if not complete else 'VERIFIED' if valid else 'NO_VALID_PAYLOAD'),tried,len(valid)

if __name__=='__main__':
 for seed in (95900,95901):
  p=bytes([seed%256])*16693;f=p+hashlib.sha256(p).digest();a=[[f[i:i+223]] for i in range(0,len(f),223)]
  for n in (1,2,4):
   b=[g[:] for g in a];c=[g[:] for g in a]
   for i in range(n):c[i].append(bytes(223))
   for budget in (0,1,4,16):
    for complete in (False,True):
     result=search([a,b,c],budget,complete);t=min(budget,2**n)
     assert result==('VERIFIED' if complete and t==2**n else 'SEARCH_INCOMPLETE',t,int(t>0))
     print(json.dumps([seed,n,budget,complete,*result]))
