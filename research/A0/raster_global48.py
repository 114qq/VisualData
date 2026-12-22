from pathlib import Path
from multiblock_budget48 import generate,search
s=Path(__file__).with_name('fullconfidence48.py').read_text()
s=s[:s.index('   for policy,counts')]+'''   blocks=[out[b::75].tobytes() for b in range(75)]
   ranks=[np.argsort(score[b::75]).tolist() for b in range(75)]
   for gb in (75,450):
    groups,a,complete=generate(blocks,ranks,gb)
    for sb in (1,64):
     status,t,total,seen=search(groups,sb,complete)
     assert all(x==p for x in seen)
     print(json.dumps([mode,seed,noise,gb,sb,status,a,t,str(total),len(seen)]),flush=True)
'''
exec(compile(s,'raster_global48','exec'))
