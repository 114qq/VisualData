import json, random, hashlib
from pathlib import Path
import cv2, numpy as np
import p025_color16 as c
from p025_palette import search

def wiener(im):
 h,w=im.shape[:2]; fy=np.fft.fftfreq(h)[:,None]; fx=np.fft.rfftfreq(w)[None,:]; H=np.exp(-2*np.pi**2*9*(fy**2+fx**2)); return np.clip(np.fft.irfft2(np.fft.rfft2(im.astype(float),axes=(0,1))*(H/(H*H+.01))[:,:,None],s=(h,w),axes=(0,1)),0,255).astype(np.uint8)

def main():
 palettes={'baseline':c.P.copy(),'RGB':search('RGB'),'Lab':search('Lab')}; rows=[]
 for g in (96,192):
  for seed in (27101,27102):
   raw=random.Random(seed+g).randbytes(((g-16)**2*4//2040)*223-32)
   for name,p in palettes.items():
    c.P=p; im=c.encode(g,raw)
    for sigma in (0,3,4):
     x=cv2.GaussianBlur(im,(0,0),sigma) if sigma else im.copy()
     if sigma: x=np.clip(x.astype(float)+np.random.default_rng(seed+g+sigma).normal(0,8,x.shape),0,255).astype(np.uint8)
     for mode in ('center','wiener'):
      try: ok=c.decode(wiener(x) if mode=='wiener' else x,2)==raw; error='' if ok else 'mismatch'
      except ValueError as e: ok=False;error=str(e)
      rows.append(dict(g=g,seed=seed,palette=name,sigma=sigma,mode=mode,exact=ok,error=error,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
    print(g,seed,name,flush=True)
 Path(__file__).with_name('results-P025-channel.json').write_text(json.dumps(rows,indent=2))
 for name in palettes:
  print(name,[(s,m,sum(r['exact'] for r in rows if r['palette']==name and r['sigma']==s and r['mode']==m)) for s in (0,3,4) for m in ('center','wiener')])
if __name__=='__main__':main()
