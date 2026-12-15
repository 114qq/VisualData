import p026_c32 as c
import p026_blind as b
import numpy as np, cv2, random, json
from pathlib import Path

def calibrate(im):
 n=im.shape[0]//8; g=n-8
 if g not in (96,192) or im.shape!=(n*8,n*8,3):raise ValueError('shape')
 m,slots,data=c.V.layout(g); mask=np.ones((g,g),bool)
 for y,x in slots+data:mask[y,x]=False
 a=im.reshape(n,8,n,8,3).transpose(0,2,1,3,4)[:,:,3:5,3:5].mean((2,3))[4:-4,4:-4]
 m=np.array(m); lo=np.median(a[mask&(m==0)],axis=0); hi=np.median(a[mask&(m==1)],axis=0)
 if np.any(hi-lo<60):raise ValueError('contrast')
 return np.clip((im.astype(np.float32)-lo)*255/(hi-lo),0,255).astype(np.uint8)

def recover(im):
 for s in (0,3,4):
  x=c.restore(im,s,.01) if s else im
  for cal in (False,True):
   try:return c.decode(calibrate(x) if cal else x),[s,cal]
   except ValueError:pass
 return None,None

def main():
 rows=[]
 for g in (96,192):
  raw=random.Random(32001+g).randbytes(((g-16)**2*5//2040)*223-32); im=c.encode(g,raw)
  shift=lambda x:np.clip(x*np.array([.65,.8,.9])+[25,12,8],0,255).astype(np.uint8)
  blur=cv2.GaussianBlur(im,(0,0),3);blur=np.clip(blur.astype(float)+np.random.default_rng(32001+g).normal(0,8,blur.shape),0,255).astype(np.uint8)
  for name,x in [('clean',im),('jpeg50',b.jpeg(im,50)),('jpeg20',b.jpeg(im,20)),('shift',shift(im)),('blur_noise',blur),('combined',b.jpeg(shift(blur),50)),('blank',np.full_like(im,255))]:
   old,_=b.recover(x); out,p=recover(x); row=dict(g=g,case=name,baseline=old==raw,exact=out==raw,accepted=out is not None,chosen=p);rows.append(row);print(row,flush=True)
 Path('calibration-results.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':main()
