from pathlib import Path
s=Path(__file__).with_name('fullconfidence48.py').read_text().replace('(95300,95301)','(96600,96601)').replace('(40,45,50)','(50,60,70)').replace('(28,32,36)','(36,44,52)')
s=s[:s.index('   for policy,counts')]+'''   for k in (1,3,4,5):
    a=4-k//2; v=np.mean([im[y::8,x::8].reshape(-1,3) for y in range(a,a+k) for x in range(a,a+k)],axis=0)
    z=np.packbits(bits5[((v[:,None]-pal)**2).sum(2).argmin(1)].ravel()); recovered=[]
    for b in range(75):
     try:recovered.append(decode(z[b::75].tobytes(),[])[:223])
     except ValueError:pass
    frame=b''.join(recovered); ok=len(recovered)==75 and hashlib.sha256(frame[:-32]).digest()==frame[-32:]; assert not ok or frame==f
    print(json.dumps([mode,seed,noise,k,int(np.count_nonzero(z!=stream)),len(recovered),bool(ok)]),flush=True)
'''
exec(compile(s,'aperture48','exec'))
