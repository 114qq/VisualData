from pathlib import Path
s=Path(__file__).with_name('target_erase48.py').read_text()
a=s.index('    for n in ((0,12,20,28)')
b=s.index('    ok=False',a)
s=s[:a]+'''    if stage<2:
     for n in ((0,12,20,28) if stage==0 else (12,)):
      for b in range(75):
       try:
        v=decode(z[b::75].tobytes(),np.argsort(q[b::75])[:n].tolist())[:223]
        if v not in pools[b]:pools[b].append(v)
       except ValueError:pass
    else:
     margins=np.stack([np.abs(d[:,bits5[:,j]==0].min(1)-d[:,bits5[:,j]==1].min(1)) for j in range(5)],1).reshape(-1,8)
     order=sorted(range(75),key=lambda b:(bool(pools[b]),np.sort(q[b::75])[:20].mean()))[:15]
     for b in order:
      rank=np.argsort(margins[b::75].ravel())[:5]
      for bit in rank:
       c=bytearray(z[b::75].tobytes()); c[bit//8]^=1<<(7-bit%8)
       try:
        v=decode(c,np.argsort(q[b::75])[:(12 if stage==2 else 20)].tolist())[:223]
        if v not in pools[b]:pools[b].append(v)
       except ValueError:pass
'''+s[b:]
exec(compile(s,'flip_target48','exec'))
