import p026_c32 as c
import cv2,numpy as np,random,json
from itertools import product
from pathlib import Path

def main():
 p=np.array(list(product(range(44,213,24),(112,144),(112,144))),np.uint8)
 palettes={'RGB':c.P.copy(),'YCC':cv2.cvtColor(p.reshape(-1,1,3),cv2.COLOR_YCrCb2RGB).reshape(-1,3).astype(float)}
 rows=[]
 for g in (96,192):
  raw=random.Random(34001+g).randbytes(((g-16)**2*5//2040)*223-32)
  for name,p in palettes.items():
   c.P=p; im=c.encode(g,raw); n=len(im)
   for offset,scale,q in [(0,1,20),(3,1,20),(7,1,20),(3,1,10),(3,.75,20),(3,.5,20)]:
    x=cv2.resize(im,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA); h=len(x)
    x=cv2.copyMakeBorder(x,offset,8,offset,8,cv2.BORDER_CONSTANT,value=(255,255,255)); ok,b=cv2.imencode('.jpg',x[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,q]); x=cv2.imdecode(b,1)[offset:offset+h,offset:offset+h,::-1];x=cv2.resize(x,(n,n),interpolation=cv2.INTER_LINEAR) if scale!=1 else x
    try: exact=c.decode(x)==raw; error=''
    except ValueError as e:exact=False;error=str(e)
    row=dict(g=g,palette=name,offset=offset,scale=scale,q=q,exact=exact,error=error);rows.append(row);print(row,flush=True)
 Path(__file__).with_name('results-offset.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':main()
