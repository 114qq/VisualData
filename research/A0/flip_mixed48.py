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
     ranked=sorted(range(75),key=lambda b:(np.sort(q[b::75])[:20].mean(),b))
     order=[b for b in ranked if not pools[b]][:8]+[b for b in ranked if pools[b]][:7]
     order+=( [b for b in ranked if b not in order][:15-len(order)] )
     assert len(set(order))==15
     for b in order:
      erasures=np.argsort(q[b::75])[:(12 if stage==2 else 20)].tolist()
      rank=[i for i in np.argsort(margins[b::75].ravel()) if i//8 not in erasures][:5]
      patterns=[(i,) for i in rank] if stage==2 else sorted(itertools.combinations(rank,2),key=lambda p:sum(margins[b::75].ravel()[i] for i in p))[:5]
      assert len(patterns)==5
      for pattern in patterns:
       c=bytearray(z[b::75].tobytes())
       for bit in pattern:
        assert bit//8 not in erasures
        c[bit//8]^=1<<(7-bit%8)
       try:
        v=decode(c,erasures)[:223]
        if v not in pools[b]:pools[b].append(v)
       except ValueError:pass
'''+s[b:]
exec(compile(s,'flip_mixed48','exec'))
