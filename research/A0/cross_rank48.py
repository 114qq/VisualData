from pathlib import Path
s=Path(__file__).with_name('missing_diag.py').read_text()
a=s.index('   pools='); b=s.index("'''",a)
s=s[:a]+'''   samples=[]
   for k in (6,5):
    w=np.clip(k/2+0.5-np.abs(np.arange(8)-3.5),0,1); w/=w.sum()
    v=sum(w[y]*w[x]*im[y::8,x::8].reshape(-1,3) for y in range(8) for x in range(8) if w[y]*w[x]>0)
    d=((v[:,None]-pal)**2).sum(2); z=np.packbits(bits5[d.argmin(1)].ravel())
    q=np.stack([np.abs(d[:,bits5[:,j]==0].min(1)-d[:,bits5[:,j]==1].min(1)) for j in range(5)],1).reshape(-1,8).min(1)
    samples.append((z,q))
   b=62; z,q=samples[0]; z2,q2=samples[1]; c=z[b::75]; bad=c!=stream[b::75]; q=q[b::75]; q2=q2[b::75]; disagree=c!=z2[b::75]
   for method in range(6):
    r=np.argsort(np.argsort(q)); t=np.argsort(np.argsort(q2))
    score=(r,r+t,np.minimum(r,t),r-64*disagree,r-128*disagree,r+t-128*disagree)[method]
    rank=np.argsort(score,kind='stable')
    for n in (4,8,12,16,20,24,28,32):
     hits=int(bad[rank[:n]].sum()); load=2*(int(bad.sum())-hits)+n
     try: ok=decode(c.tobytes(),rank[:n].tolist())[:223]==f[b*223:(b+1)*223]
     except ValueError: ok=False
     assert load>32 or ok
     print(json.dumps([method,n,hits,load,int(ok)]))
'''+s[b:]
exec(compile(s,'cross_rank48','exec'))
