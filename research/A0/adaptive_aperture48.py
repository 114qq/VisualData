from pathlib import Path
s=Path(__file__).with_name('fullconfidence48.py').read_text().replace('(95300,95301)','(96800,96801)').replace('(40,45,50)','(60,65,70)').replace('(28,32,36)','(40,42,44)')
s=s[:s.index('   for policy,counts')]+'''   k=6 if mode=='RGB' else 4
   w=np.clip(k/2+0.5-np.abs(np.arange(8)-3.5),0,1); w/=w.sum()
   v=sum(w[y]*w[x]*im[y::8,x::8].reshape(-1,3) for y in range(8) for x in range(8) if w[y]*w[x]>0)
   d=((v[:,None]-pal)**2).sum(2); z=np.packbits(bits5[d.argmin(1)].ravel())
   m=np.stack([np.abs(d[:,bits5[:,j]==0].min(1)-d[:,bits5[:,j]==1].min(1)) for j in range(5)],1).reshape(-1,8)
   for policy in ('base','min','sum','exp'):
    q=m.min(1) if policy in ('base','min') else m.sum(1) if policy=='sum' else -np.exp(-m/500).sum(1)
    recovered=[]; calls=0
    for b in range(75):
     c=z[b::75].tobytes(); rank=np.argsort(q[b::75]); r=None
     for n in ((0,) if policy=='base' else (0,12,16,20,24)):
      calls+=1
      try:r=decode(c,rank[:n].tolist())[:223];break
      except ValueError:pass
     if r is not None:recovered.append(r)
    frame=b''.join(recovered); ok=len(recovered)==75 and hashlib.sha256(frame[:-32]).digest()==frame[-32:]; assert not ok or frame==f
    print(json.dumps([mode,seed,noise,policy,int(np.count_nonzero(z!=stream)),len(recovered),calls,bool(ok)]),flush=True)
'''
exec(compile(s,'adaptive_aperture48','exec'))
