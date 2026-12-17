from pathlib import Path
s=Path(__file__).with_name('fullconfidence48.py').read_text().replace('(95300,95301)','(97000,97001)').replace('(40,45,50)','(65,70,75)').replace('(28,32,36)','(42,44,46)')
s=s[:s.index('   for policy,counts')]+'''   k=6 if mode=='RGB' else 4
   w=np.clip(k/2+0.5-np.abs(np.arange(8)-3.5),0,1); w/=w.sum()
   v=sum(w[y]*w[x]*im[y::8,x::8].reshape(-1,3) for y in range(8) for x in range(8) if w[y]*w[x]>0)
   d=((v[:,None]-pal)**2).sum(2); z=np.packbits(bits5[d.argmin(1)].ravel())
   q=np.stack([np.abs(d[:,bits5[:,j]==0].min(1)-d[:,bits5[:,j]==1].min(1)) for j in range(5)],1).reshape(-1,8).min(1)
   blocks=[None]*75; calls=0
   for stage,counts in enumerate(((0,),(12,16,20,24),(4,8,10,14,18,22,26,28,30),(6,32))):
    for b in range(75):
     if blocks[b] is not None:continue
     c=z[b::75].tobytes(); rank=np.argsort(q[b::75])
     for n in counts:
      calls+=1
      try:blocks[b]=decode(c,rank[:n].tolist())[:223];break
      except ValueError:pass
    frame=b''.join(x for x in blocks if x is not None); ok=frame==f
    print(json.dumps([mode,seed,noise,stage,sum(x is not None for x in blocks),sum(x==f[b*223:(b+1)*223] for b,x in enumerate(blocks)),calls,ok]),flush=True)
'''
exec(compile(s,'targeted48','exec'))
