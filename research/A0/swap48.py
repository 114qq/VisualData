from pathlib import Path
s=Path(__file__).with_name('cross_rank48.py').read_text()
a=s.index('   for method in range(6):'); b=s.index("'''+s[b:]",a)
s=s[:a]+'''   import itertools
   rank=np.argsort(q,kind='stable'); base=rank[:16].tolist()
   pairs=list(itertools.product(range(12,16),range(16,22)))
   patterns=[((i,),(j,)) for i,j in pairs]
   patterns+=list(itertools.islice(itertools.product(itertools.combinations(range(12,16),2),itertools.combinations(range(16,22),2)),24))
   for i,j in patterns:
    er=[x for k,x in enumerate(base) if k not in i]+[int(rank[k]) for k in j]
    assert len(set(er))==16
    hits=int(bad[er].sum()); load=2*(int(bad.sum())-hits)+16
    try: ok=decode(c.tobytes(),er)[:223]==f[b*223:(b+1)*223]
    except ValueError: ok=False
    assert load>32 or ok
    print(json.dumps([list(i),list(j),hits,load,int(ok)]))
'''+s[b:]
exec(compile(s,'swap48','exec'))
