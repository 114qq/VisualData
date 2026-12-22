from pathlib import Path
from multiblock_budget48 import search
s=Path(__file__).with_name('fullconfidence48.py').read_text()
s=s[:s.index('   for policy,counts')]+'''   groups=[[] for _ in range(75)]
   for count in (0,12,16,20,24,32):
    for b in range(75):
     try:
      v=decode(out[b::75].tobytes(),np.argsort(score[b::75])[:count].tolist())[:223]
      if v not in groups[b]:groups[b].append(v)
     except ValueError:pass
    if count in (16,20,24,32):
     status,t,total,seen=search(groups,64,count==32)
     assert all(x==p for x in seen)
     coverage=all(f[b*223:(b+1)*223] in groups[b] for b in range(75))
     print(json.dumps([mode,seed,noise,count,status,t,str(total),len(seen),coverage]),flush=True)
'''
exec(compile(s,'prune48','exec'))
