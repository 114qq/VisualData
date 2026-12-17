from dynamic48 import Dynamic
from erasure48 import enc,decode
import random,hashlib,json
class Generator:
 def __init__(self,blocks,ranks):
  self.blocks=blocks;self.ranks=ranks;self.groups=[[] for _ in blocks];self.pos=0
 def advance(self,budget):
  if type(budget) is not int or budget<0:raise ValueError('budget')
  for _ in range(min(budget,450-self.pos)):
   s=(0,12,16,20,24,32)[self.pos//75];i=self.pos%75;self.pos+=1
   try:
    v=decode(self.blocks[i],self.ranks[i][:s])[:223]
    if v not in self.groups[i]:self.groups[i].append(v)
   except ValueError:pass
  return self.pos==450
for seed in range(96400,96402):
 r=random.Random(seed);p=r.randbytes(16693);f=p+hashlib.sha256(p).digest();base=[enc(f[i:i+223]) for i in range(0,len(f),223)]
 for n in (2,4):
  for errors in (16,20,24):
   blocks=list(base);ranks=[]
   for i,c in enumerate(blocks):
    bad=set(r.sample(range(255),errors)) if i<n else set();v=bytearray(c)
    for j in sorted(bad):v[j]^=r.randrange(1,256)
    blocks[i]=bytes(v);ranks.append(sorted(range(255),key=lambda j:r.random()-(0.5 if j in bad else 0)))
   gen=Generator(blocks,ranks);d=Dynamic()
   for gb,sb in ((75,1),(150,1),(150,16),(75,64)):
    before=gen.pos;old=d.tried;complete=gen.advance(gb);d.extend(gen.groups,complete);status=d.advance(sb)
    assert gen.pos-before<=gb and d.tried-old<=sb and d.valid<={p}
    assert complete or status=='SEARCH_INCOMPLETE'
    print(json.dumps([seed,n,errors,gen.pos,d.tried,status,len(d.valid)]),flush=True)
