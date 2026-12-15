import numpy as np, cv2, json, random
from pathlib import Path
try: import p026_c32 as c
except ImportError: import c32 as c
from itertools import product

def palette():
 # OpenCV uses Y, Cr, Cb order; avoid out-of-gamut clipping.
 # 8 luminance levels, 4 chroma combinations
 ycc=np.array(list(product(range(44,213,24),(112,144),(112,144))),np.uint8)
 return cv2.cvtColor(ycc.reshape(-1,1,3),cv2.COLOR_YCrCb2RGB).reshape(-1,3).astype(float)

def main():
 rows=[]; palettes={'RGB':c.P.copy(),'YCC':palette()}
 for name,p in palettes.items():
  c.P=p
  for seed in (33001,33002):
   g=96; raw=random.Random(seed).randbytes(3313); im=c.encode(g,raw)
   _,_,cells=c.V.layout(g); coords=np.array(cells[:408*15])+4
   def sample(x):
    a=x.reshape(104,8,104,8,3).transpose(0,2,1,3,4)[:,:,3:5,3:5].mean((2,3));v=a[coords[:,0],coords[:,1]];return ((v[:,None]-p)**2).sum(2).argmin(1)
   ref=sample(im)
   for q in (100,50,30,20,10):
    ok,b=cv2.imencode('.jpg',im[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,q]); x=cv2.imdecode(b,1)[:,:,::-1]; pred=sample(x)
    try: exact=c.decode(x)==raw
    except ValueError:exact=False
    rows.append(dict(palette=name,seed=seed,quality=q,errors=int((pred!=ref).sum()),symbols=len(ref),exact=exact));print(rows[-1],flush=True)
 Path(__file__).with_name('results.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':main()
