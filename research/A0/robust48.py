from pathlib import Path
from rs_actual import dec
s=Path(__file__).with_name('test_payload_clean.py').read_text()
s=s.replace("('binary','RGB','YCC')","('RGB','YCC')").replace('(96,192)','(192,)').replace('(800,480,240)','(240,320)')
s=s.replace("raw=hashlib.sha256(f'{mode}/{g}'.encode()).digest()", "raw=np.random.default_rng(94001).bytes(223*j-32)")
s=s[:s.index('; q=w.reshape')]+'''
   for damage in ('clean','blur','noise','offset','blur_noise','combined'):
    img=im.copy(); shift=0.
    if 'blur' in damage or damage=='combined': img=cv.GaussianBlur(img,(0,0),0.7)
    if 'noise' in damage or damage=='combined': img=np.clip(img.astype(float)+np.random.default_rng(94002).normal(0,5,img.shape),0,255).astype(np.uint8)
    if damage in ('offset','combined'): shift=0.5
    pts=np.stack(((x[:len(v)]+4)*8+3.5,(y[:len(v)]+4)*8+3.5),axis=-1).astype(np.float64)
    xy=(cv.perspectiveTransform(pts.reshape(-1,1,2),F).reshape(-1,2)+shift).astype(np.float32)
    for name,interp in [('nearest',cv.INTER_NEAREST),('linear',cv.INTER_LINEAR)]:
     vv=cv.remap(img,xy[:,0].reshape(-1,1),xy[:,1].reshape(-1,1),interp).reshape(-1,3).astype(float)
     bb=(((((vv[:,None]-pal)**2).sum(2).argmin(1))[:,None]>>np.arange(4,-1,-1))&1).ravel()
     out=np.packbits(bb).tobytes(); failed=[]; corrected=[]
     for i in range(j):
      try: corrected.append(dec(out[i::j])[:223])
      except ValueError: failed.append(i)
     print(json.dumps(dict(mode=mode,width=width,damage=damage,scheme=name,errors=sum(a!=b for a,b in zip(out,stream)),failed=len(failed),exact=not failed and b''.join(corrected)==frame)),flush=True)
'''
exec(compile(s,'robust48','exec'))
