from pathlib import Path
from rs_actual import dec
s=Path(__file__).with_name('test_payload_clean.py').read_text()
s=s.replace("('binary','RGB','YCC')","('RGB','YCC')").replace('(96,192)','(192,)').replace('(800,480,240)','(200,220,240,260,280,320)')
s=s[:s.index('; q=w.reshape')]+'''
   for lo,hi in [(2,6),(3,5),(3,4),(4,5)]:
    q=w.reshape(g+8,8,g+8,8,3).transpose(0,2,1,3,4)[4:-4,4:-4,lo:hi,lo:hi].mean((2,3)); vv=q[y[:len(v)],x[:len(v)]]
    bb=(((((vv[:,None]-pal)**2).sum(2).argmin(1))[:,None]>>np.arange(4,-1,-1))&1).ravel()
    out=np.packbits(bb).tobytes(); failed=[]; corrected=[]
    for i in range(j):
     try: corrected.append(dec(out[i::j])[:223])
     except ValueError: failed.append(i)
    print(json.dumps(dict(mode=mode,width=width,lo=lo,hi=hi,errors=sum(a!=b for a,b in zip(out,stream)),failed=failed,exact=not failed and b''.join(corrected)==frame)),flush=True)
'''
exec(compile(s,'resample48','exec'))
