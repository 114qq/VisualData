import json, random, time
from pathlib import Path
import cv2, numpy as np
try:
 import p025_color16 as c
except ImportError:
 import pilot as c

def restore(im,s,k):
 h,w=im.shape[:2]; y=np.fft.fftfreq(h)[:,None]; x=np.fft.rfftfreq(w)[None,:]; H=np.exp(-2*np.pi**2*s*s*(x*x+y*y))
 return np.clip(np.fft.irfft2(np.fft.rfft2(im.astype(float),axes=(0,1))*(H/(H*H+k))[:,:,None],s=(h,w),axes=(0,1)),0,255).astype(np.uint8)

def recover(im):
 for s,k in [(0,0),(3,.01),(2,.01),(4,.01),(4,.003),(3,.003)]:
  try:return c.decode(im if not s else restore(im,s,k),2),(s,k)
  except ValueError:pass
 return None,None

def main():
 rows=[]
 for g in (96,192):
  raw=random.Random(28101+g).randbytes(((g-16)**2*4//2040)*223-32); im=c.encode(g,raw)
  for sigma in (0,2.5,3.5,4):
   x=cv2.GaussianBlur(im,(0,0),sigma) if sigma else im.copy()
   if sigma:x=np.clip(x.astype(float)+np.random.default_rng(28101+g+int(sigma*10)).normal(0,8,x.shape),0,255).astype(np.uint8)
   start=time.monotonic(); out,p=recover(x); row=dict(g=g,sigma=sigma,exact=out==raw,chosen=p,seconds=round(time.monotonic()-start,3)); rows.append(row);print(row,flush=True)
 Path(__file__).with_name('adaptive-results.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':main()
