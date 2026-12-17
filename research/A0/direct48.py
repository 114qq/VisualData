from pathlib import Path
from rs_actual import dec
s=Path(__file__).with_name('test_payload_clean.py').read_text()
s=s.replace("('binary','RGB','YCC')","('RGB','YCC')").replace('(96,192)','(192,)').replace('(800,480,240)','(200,220,240,260,280,320)')
s=s[:s.index('; q=w.reshape')]+'''
   for name,offset,interp in [('linear_center',3.5,cv.INTER_LINEAR),('nearest_center',3.5,cv.INTER_NEAREST),('linear_left',3.,cv.INTER_LINEAR),('linear_right',4.,cv.INTER_LINEAR)]:
    pts=np.stack(((x[:len(v)]+4)*8+offset,(y[:len(v)]+4)*8+offset),axis=-1).astype(np.float64)
    xy=cv.perspectiveTransform(pts.reshape(-1,1,2),F).reshape(-1,2).astype(np.float32)
    vv=cv.remap(im,xy[:,0].reshape(-1,1),xy[:,1].reshape(-1,1),interp).reshape(-1,3).astype(float)
    bb=(((((vv[:,None]-pal)**2).sum(2).argmin(1))[:,None]>>np.arange(4,-1,-1))&1).ravel()
    out=np.packbits(bb).tobytes(); failed=[]; corrected=[]
    for i in range(j):
     try: corrected.append(dec(out[i::j])[:223])
     except ValueError: failed.append(i)
    print(json.dumps(dict(mode=mode,width=width,scheme=name,errors=sum(a!=b for a,b in zip(out,stream)),failed=failed,exact=not failed and b''.join(corrected)==frame)),flush=True)
'''
exec(compile(s,'direct48','exec'))
