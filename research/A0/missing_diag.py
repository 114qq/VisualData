from pathlib import Path
s=Path(__file__).with_name('fullconfidence48.py').read_text().replace("('RGB','YCC')","('RGB',)").replace('(95300,95301)','(98000,)').replace('(40,45,50)','(65,70)')
s=s[:s.index('   for policy,counts')]+'''   if noise!=70: continue
   pools=[set() for _ in range(75)]; diagnostics=[]
   for k in (6,5,7,4):
    w=np.clip(k/2+0.5-np.abs(np.arange(8)-3.5),0,1); w/=w.sum()
    v=sum(w[y]*w[x]*im[y::8,x::8].reshape(-1,3) for y in range(8) for x in range(8) if w[y]*w[x]>0)
    d=((v[:,None]-pal)**2).sum(2); z=np.packbits(bits5[d.argmin(1)].ravel())
    q=np.stack([np.abs(d[:,bits5[:,j]==0].min(1)-d[:,bits5[:,j]==1].min(1)) for j in range(5)],1).reshape(-1,8).min(1)
    for b in range(75):
     rank=np.argsort(q[b::75]); c=z[b::75]; bad=c!=stream[b::75]
     for n in ((0,12,20,28) if k==6 else (12,)):
      try: pools[b].add(decode(c.tobytes(),rank[:n].tolist())[:223])
      except ValueError: pass
     diagnostics.append([k,b,int(bad.sum()),[[n,int(bad[rank[:n]].sum()),int(2*(bad.sum()-bad[rank[:n]].sum())+n)] for n in range(0,33,4)]])
   missing=[b for b in range(75) if f[b*223:(b+1)*223] not in pools[b]]
   print(json.dumps({'missing':missing,'filled':sum(bool(p) for p in pools),'rows':[r for r in diagnostics if r[1] in missing]}))
'''
exec(compile(s,'missing_diag','exec'))
