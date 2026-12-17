from pathlib import Path
s=Path(__file__).with_name('fullconfidence48.py').read_text().replace('(95300,95301)','(98000,98001)').replace('(40,45,50)','(65,70,75)').replace('(28,32,36)','(42,44,46)')
s=s[:s.index('   for policy,counts')]+'''   import itertools
   pools=[[] for _ in range(75)]
   for stage,k in enumerate((6,5,5,5) if mode=='RGB' else (4,5,5,5)):
    w=np.clip(k/2+0.5-np.abs(np.arange(8)-3.5),0,1); w/=w.sum()
    v=sum(w[y]*w[x]*im[y::8,x::8].reshape(-1,3) for y in range(8) for x in range(8) if w[y]*w[x]>0)
    d=((v[:,None]-pal)**2).sum(2); z=np.packbits(bits5[d.argmin(1)].ravel())
    q=np.stack([np.abs(d[:,bits5[:,j]==0].min(1)-d[:,bits5[:,j]==1].min(1)) for j in range(5)],1).reshape(-1,8).min(1)
    for n in ((0,12,20,28) if stage==0 else ((12,),(16,),(24,))[stage-1]):
     for b in range(75):
      try:
       v=decode(z[b::75].tobytes(),np.argsort(q[b::75])[:n].tolist())[:223]
       if v not in pools[b]:pools[b].append(v)
      except ValueError:pass
    ok=False
    for combo in itertools.islice(itertools.product(*pools),64):
     frame=b''.join(combo)
     if hashlib.sha256(frame[:-32]).digest()==frame[-32:]:
      assert frame==f; ok=True
    covered=sum(f[b*223:(b+1)*223] in p for b,p in enumerate(pools))
    print(json.dumps([mode,seed,noise,k,covered,sum(bool(p) for p in pools),int(ok),300+75*stage]),flush=True)
'''
exec(compile(s,'target_erase48','exec'))
