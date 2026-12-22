from pathlib import Path
from rs_actual import dec
s=Path(__file__).with_name('test_payload_clean.py').read_text()
s=s.replace("('binary','RGB','YCC')","('RGB','YCC')").replace('(96,192)','(192,)').replace('(800,480,240)','(240,320)')
s=s.replace("raw=hashlib.sha256(f'{mode}/{g}'.encode()).digest()",'raw=np.random.default_rng(94005).bytes(223*j-32)')
s=s[:s.index('; q=w.reshape')]+'''
   v=pal[b.reshape(-1,5)@np.array([16,8,4,2,1])]
   pts=np.stack(((x[:len(v)]+4)*8+3.5,(y[:len(v)]+4)*8+3.5),axis=-1).astype(np.float64)
   for case,amp in enumerate((0,.25,.5,.75)):
    noisy=dst+np.random.default_rng(95000+case).uniform(-amp,amp,(4,2)).astype(np.float32)
    def sample(c,stride=1):
     h=cv.getPerspectiveTransform(src,c.astype(np.float32)); p=cv.perspectiveTransform(pts[::stride].reshape(-1,1,2),h).reshape(-1,2).astype(np.float32)
     return cv.remap(im,p[:,0].reshape(-1,1),p[:,1].reshape(-1,1),cv.INTER_NEAREST).reshape(-1,3).astype(float)
    def cost(c):return ((sample(c,64)[:,None]-pal)**2).sum(2).min(1).mean()
    best=noisy.copy(); score=cost(best)
    for step in (.5,.25,.125):
     for k in range(8):
      for sign in (-1,1):
       c=best.copy(); c.flat[k]+=sign*step; trial=cost(c)
       if trial<score:best,score=c,trial
    for name,c in [('baseline',noisy),('refined',best),('oracle',dst)]:
     vv=sample(c); bits_out=(((((vv[:,None]-pal)**2).sum(2).argmin(1))[:,None]>>np.arange(4,-1,-1))&1).ravel()
     out=np.packbits(bits_out).tobytes(); failed=0; corrected=[]
     for block in range(j):
      try: corrected.append(dec(out[block::j])[:223])
      except ValueError: failed+=1
     print(json.dumps(dict(mode=mode,width=width,amp=amp,scheme=name,errors=sum(a!=b for a,b in zip(out,stream)),failed=failed,exact=not failed and b''.join(corrected)==frame)),flush=True)
'''
exec(compile(s,'corner48','exec'))
