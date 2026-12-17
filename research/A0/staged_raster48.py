from pathlib import Path
from stage_delta48 import search
s=Path(__file__).with_name('fullconfidence48.py').read_text()
s=s[:s.index('   for policy,counts')]+'''   groups=[[] for _ in range(75)]; snapshots=[]
   for count in (0,12,16,20,24,32):
    for b in range(75):
     try:
      v=decode(out[b::75].tobytes(),np.argsort(score[b::75])[:count].tolist())[:223]
      if v not in groups[b]:groups[b].append(v)
     except ValueError:pass
    if count in (16,24,32):snapshots.append([g[:] for g in groups])
   for budget in (0,1,16,64):
    status,t,n=search(snapshots,budget,True)
    print(json.dumps([mode,seed,noise,budget,status,t,n]),flush=True)
'''
exec(compile(s,'staged_raster48','exec'))
