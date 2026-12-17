from pathlib import Path
s=Path(__file__).with_name('frame_margin48.py').read_text()
s=s[:s.index('   blocks=[None]')]+'''   import itertools
   pools=[[] for _ in range(75)]; calls=0
   for n in (0,12,20,28):
    for b in range(75):
     calls+=1
     try:
      v=decode(z[b::75].tobytes(),np.argsort(q[b::75])[:n].tolist())[:223]
      if v not in pools[b]:pools[b].append(v)
     except ValueError:pass
    filled=sum(bool(p) for p in pools); tested=0; ok=False
    for combo in itertools.islice(itertools.product(*pools),64):
     tested+=1; frame=b''.join(combo)
     if hashlib.sha256(frame[:-32]).digest()==frame[-32:]:
      assert frame==f; ok=True
    print(json.dumps([mode,seed,noise,n,filled,calls,tested,int(ok)]),flush=True)
\x27\x27\x27
exec(compile(s,'reopen48','exec'))
'''
exec(compile(s,'reopen_wrapper','exec'))
