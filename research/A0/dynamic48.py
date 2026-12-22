import itertools, hashlib, math, json, random
class Dynamic:
 def __init__(self):
  self.groups=[[] for _ in range(75)]; self.pending=[]; self.tried=0; self.valid=set(); self.complete=False
 def extend(self,groups,complete=False):
  if self.complete or type(complete) is not bool or len(groups)!=75 or any(type(x)!=bytes or len(x)!=223 for g in groups for x in g):raise ValueError('input')
  new=[list(dict.fromkeys(g)) for g in groups]; old=self.groups
  if any(not set(a)<=set(b) for a,b in zip(old,new)):raise ValueError('monotonic')
  for i in range(75):
   pools=old[:i]+[[x for x in new[i] if x not in old[i]]]+new[i+1:]
   if all(pools):self.pending.append(itertools.product(*pools))
  self.groups=new;self.complete=complete
 def advance(self,budget):
  if type(budget) is not int or budget<0:raise ValueError('budget')
  while budget and self.pending and len(self.valid)<2:
   combo=next(self.pending[0],None)
   if combo is None:self.pending.pop(0);continue
   self.tried+=1;budget-=1;f=b''.join(combo)
   if hashlib.sha256(f[:-32]).digest()==f[-32:]:self.valid.add(f[:-32])
  return 'AMBIGUOUS' if len(self.valid)>1 else 'SEARCH_INCOMPLETE' if not self.complete or self.tried<math.prod(map(len,self.groups)) else 'VERIFIED' if self.valid else 'NO_VALID_PAYLOAD'
if __name__=='__main__':
 for seed in range(96200,96208):
  p=random.Random(seed).randbytes(16693);q=p[:-1]+bytes([p[-1]^1])
  def chunks(p):
   f=p+hashlib.sha256(p).digest();return [[f[i:i+223]] for i in range(0,len(f),223)]
  a=chunks(p);b=chunks(q)
  for case in range(6):
   g=[x[:] for x in a];h=[x[:] for x in a]
   if case==0:g[0]=[]
   if case==1:h[-1]+=b[-1]
   if case==2:h[0]+=[bytes(223)]
   if case==3:g[0]=h[0]=[]
   if case==4:h[0]+=[bytes(223)]
   if case==5:h[0]+=[a[0][0]]
   c=Dynamic();c.extend(g);assert c.advance(0 if case==2 else 1)=='SEARCH_INCOMPLETE';c.extend(h,case!=4);status=c.advance(64)
   valid=set();total=0
   for combo in itertools.product(*(list(dict.fromkeys(x)) for x in h)):
    total+=1;f=b''.join(combo)
    if hashlib.sha256(f[:-32]).digest()==f[-32:]:valid.add(f[:-32])
   expected=['VERIFIED','AMBIGUOUS','VERIFIED','NO_VALID_PAYLOAD','SEARCH_INCOMPLETE','VERIFIED'][case]
   assert status==expected and c.valid==valid and c.tried==total
   print(json.dumps([seed,case,status,c.tried,len(valid)]))
