from pathlib import Path
from dynamic48 import Dynamic
s=Path(__file__).with_name('hard_budget48.py').read_text().split('for seed in range')[0]
exec(s)
s=Path(__file__).with_name('fullconfidence48.py').read_text()
s=s[:s.index('   for policy,counts')]+'''   gen=Generator([out[b::75].tobytes() for b in range(75)],[np.argsort(score[b::75]).tolist() for b in range(75)]); d=Dynamic()
   for gb,sb in ((75,1),(150,1),(150,16),(75,64)):
    before=gen.pos; old=d.tried; complete=gen.advance(gb); d.extend(gen.groups,complete); status=d.advance(sb)
    assert gen.pos-before==gb and d.tried-old<=sb and d.valid<={p}
    assert complete or status=='SEARCH_INCOMPLETE'
    print(json.dumps([mode,seed,noise,gen.pos,d.tried,status,len(d.valid)]),flush=True)
'''
exec(compile(s,'raster_hard48','exec'))
