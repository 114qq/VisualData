from pathlib import Path
from rs_actual import dec
s=Path(__file__).with_name('test_payload_clean.py').read_text()
s=s.replace("('binary','RGB','YCC')","('RGB','YCC')").replace('(96,192)','(192,)').replace('(800,480,240)','(240,320)')
s=s.replace("raw=hashlib.sha256(f'{mode}/{g}'.encode()).digest()",'raw=np.random.default_rng(94004).bytes(223*j-32)')
s=s[:s.index('; q=w.reshape')]+'''
   pts=np.stack(((x[:len(v)]+4)*8+3.5,(y[:len(v)]+4)*8+3.5),axis=-1).astype(np.float64)
   base=cv.perspectiveTransform(pts.reshape(-1,1,2),F).reshape(-1,2)
   for dx,dy in [(0,0),(.37,-.62),(-.43,.18),(.71,.29)]:
    xy=(base+[dx,dy]).astype(np.float32)
    def sample(d, stride=1):
     p=xy[::stride]+np.array(d,np.float32)
     return cv.remap(im,p[:,0].reshape(-1,1),p[:,1].reshape(-1,1),cv.INTER_NEAREST).reshape(-1,3).astype(float)
    def cost(d):return ((sample(d,16)[:,None]-pal)**2).sum(2).min(1).mean()
    best=min(((a/4,b/4) for a in range(-3,4) for b in range(-3,4)),key=cost)
    for name,d in [('baseline',(0,0)),('grid',best),('oracle',(-dx,-dy))]:
     vv=sample(d); bb=(((((vv[:,None]-pal)**2).sum(2).argmin(1))[:,None]>>np.arange(4,-1,-1))&1).ravel()
     out=np.packbits(bb).tobytes(); failed=0; corrected=[]
     for i in range(j):
      try: corrected.append(dec(out[i::j])[:223])
      except ValueError: failed+=1
     print(json.dumps(dict(mode=mode,width=width,offset=[dx,dy],scheme=name,delta=d,errors=sum(a!=b for a,b in zip(out,stream)),failed=failed,exact=not failed and b''.join(corrected)==frame)),flush=True)
'''
exec(compile(s,'refine2d48','exec'))
