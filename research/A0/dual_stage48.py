from pathlib import Path
from stage_delta48 import search
import itertools
s=Path(__file__).with_name('fullconfidence48.py').read_text()
s=s[:s.index('   for policy,counts')]+'''   groups=[[] for _ in range(75)]; snapshots=[]; attempts=0
   ranks=[np.argsort(score[b::75]).tolist() for b in range(75)]
   for count in (0,12,16,20,24,32):
    for b in range(75):
     attempts+=1
     try:
      v=decode(out[b::75].tobytes(),ranks[b][:count])[:223]
      if v not in groups[b]:groups[b].append(v)
     except ValueError:pass
    if count in (16,32):
     snapshots.append([g[:] for g in groups]); complete=attempts==450
     for budget in (1,64):
      status,t,n=search((snapshots+[snapshots[-1]]*3)[:3],budget,complete)
      valid=[]
      for combo in itertools.islice(itertools.product(*groups),budget):
       frame=b''.join(combo)
       if hashlib.sha256(frame[:-32]).digest()==frame[-32:]:valid.append(frame)
      assert all(x==f for x in valid)
      assert n==len(set(valid))
      print(json.dumps([mode,seed,noise,attempts,budget,status,t,n]),flush=True)
'''
exec(compile(s,'dual_stage48','exec'))
