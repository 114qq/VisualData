from pathlib import Path
s=Path(__file__).with_name('fullconfidence48.py').read_text().replace('(95300,95301)','(96500,96501)')
s=s[:s.index('   for policy,counts')]+'''   truth=stream
   for method in ('center','mean','softmin','softsum'):
    if method=='center': z=out; q=score
    else:
     v=np.mean([im[y::8,x::8].reshape(-1,3) for y in (3,4,5) for x in (3,4,5)],axis=0)
     dist=((v[:,None]-pal)**2).sum(2); h=bits5[dist.argmin(1)]; z=np.packbits(h.ravel())
     m=np.stack([np.abs(dist[:,bits5[:,k]==0].min(1)-dist[:,bits5[:,k]==1].min(1)) for k in range(5)],1).reshape(-1,8)
     q=m.min(1) if method!='softsum' else -np.exp(-m/500).sum(1)
     if method=='mean':q=np.ones(len(z))
    recovered=[]
    for b in range(75):
     c=z[b::75].tobytes(); rank=np.argsort(q[b::75]); v=None
     for k in ((0,) if method=='mean' else (0,12,16,20)):
      try:v=decode(c,rank[:k].tolist())[:223];break
      except ValueError:pass
     if v is not None:recovered.append(v)
    frame=b''.join(recovered); ok=len(recovered)==75 and hashlib.sha256(frame[:-32]).digest()==frame[-32:];assert not ok or frame==f
    print(json.dumps([mode,seed,noise,method,int(np.count_nonzero(z!=truth)),len(recovered),bool(ok)]),flush=True)
'''
exec(compile(s,'soft48','exec'))
