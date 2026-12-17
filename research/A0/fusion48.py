from pathlib import Path
s=Path(__file__).with_name('fullconfidence48.py').read_text().replace('(95300,95301)','(96900,96901)').replace('(40,45,50)','(65,70,75)').replace('(28,32,36)','(42,44,46)')
s=s[:s.index('   for policy,counts')]+'''   groups=[[] for _ in range(75)]; calls=0
   for k in ((6,5,7,4) if mode=='RGB' else (4,5,3,6)):
    w=np.clip(k/2+0.5-np.abs(np.arange(8)-3.5),0,1); w/=w.sum()
    v=sum(w[y]*w[x]*im[y::8,x::8].reshape(-1,3) for y in range(8) for x in range(8) if w[y]*w[x]>0)
    d=((v[:,None]-pal)**2).sum(2); z=np.packbits(bits5[d.argmin(1)].ravel())
    q=np.stack([np.abs(d[:,bits5[:,j]==0].min(1)-d[:,bits5[:,j]==1].min(1)) for j in range(5)],1).reshape(-1,8).min(1)
    for b in range(75):
     rank=np.argsort(q[b::75]); c=z[b::75].tobytes()
     for n in (0,12,16,20,24):
      calls+=1
      try:r=decode(c,rank[:n].tolist())[:223]
      except ValueError:continue
      if r not in groups[b]:groups[b].append(r)
      break
    import itertools
    found=False; tried=0
    for combo in itertools.islice(itertools.product(*groups),64):
     tried+=1; frame=b''.join(combo)
     if hashlib.sha256(frame[:-32]).digest()==frame[-32:]:
      assert frame==f; found=True
    print(json.dumps([mode,seed,noise,k,sum(bool(g) for g in groups),calls,tried,found]),flush=True)
'''
exec(compile(s,'fusion48','exec'))
