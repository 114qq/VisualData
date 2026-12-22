from pathlib import Path
s=Path(__file__).with_name('flip_target48.py').read_text()
s=s.replace('rank=np.argsort(margins[b::75].ravel())[:5]', '''erasures=np.argsort(q[b::75])[:(12 if stage==2 else 20)].tolist()
      rank=[i for i in np.argsort(margins[b::75].ravel()) if i//8 not in erasures][:5]
      assert len(rank)==5 and all(i//8 not in erasures for i in rank)''')
s=s.replace('decode(c,np.argsort(q[b::75])[:(12 if stage==2 else 20)].tolist())','decode(c,erasures)')
exec(compile(s,'flip_disjoint48','exec'))
