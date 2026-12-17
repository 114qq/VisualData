import hashlib,itertools,json,random
class Cursor:
 def __init__(self,groups):
  self.iterator=itertools.product(*groups);self.total=__import__('math').prod(map(len,groups));self.tried=0;self.valid=set()
 def advance(self,budget):
  if type(budget) is not int or budget<0:raise ValueError('budget')
  for combo in itertools.islice(self.iterator,budget if len(self.valid)<2 else 0):
   self.tried+=1;f=b''.join(combo)
   if hashlib.sha256(f[:-32]).digest()==f[-32:]:self.valid.add(f[:-32])
   if len(self.valid)>1:break
  return ('AMBIGUOUS' if len(self.valid)>1 else 'SEARCH_INCOMPLETE' if self.tried<self.total else 'VERIFIED' if self.valid else 'NO_VALID_PAYLOAD',self.tried,len(self.valid))
if __name__=='__main__':
 for seed in range(96100,96108):
  p=random.Random(seed).randbytes(16693);f=p+hashlib.sha256(p).digest();a=[[f[i:i+223]] for i in range(0,len(f),223)]
  for n in (1,2,4):
   g=[x[:] for x in a]
   for i in range(n):g[i].append(bytes(223))
   for schedule in ((1,1,14),(0,3,13)):
    c=Cursor(g);steps=[c.advance(b) for b in schedule];expected=Cursor(g).advance(sum(schedule));assert steps[-1]==expected==('VERIFIED',2**n,1);assert c.valid=={p}
    print(json.dumps([seed,n,list(schedule),[x[1] for x in steps],steps[-1][0]]))
