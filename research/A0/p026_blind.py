import p026_c32 as c
import numpy as np, cv2, random, json
from pathlib import Path

def recover(im):
 for s in (0,3,4):
  try:return c.decode(c.restore(im,s,.01) if s else im),s
  except ValueError:pass
 return None,None

def jpeg(im,q):
 ok,b=cv2.imencode('.jpg',im[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,q]);return cv2.imdecode(b,1)[:,:,::-1]
def main():
 rows=[]
 for g in (96,192):
  raw=random.Random(31001+g).randbytes(((g-16)**2*5//2040)*223-32); im=c.encode(g,raw)
  shift=lambda x:np.clip(x*np.array([.65,.8,.9])+[25,12,8],0,255).astype(np.uint8)
  blur=cv2.GaussianBlur(im,(0,0),3); blur=np.clip(blur.astype(float)+np.random.default_rng(31001+g).normal(0,8,blur.shape),0,255).astype(np.uint8)
  for name,x in [('clean',im),('jpeg50',jpeg(im,50)),('jpeg20',jpeg(im,20)),('shift',shift(im)),('blur_noise',blur),('combined',jpeg(shift(blur),50)),('blank',np.full_like(im,255))]:
   out,p=recover(x);row=dict(g=g,case=name,accepted=out is not None,exact=out==raw,chosen=p);rows.append(row);print(row,flush=True)
 Path('blind-results.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':main()
