try: import p026_c32 as c
except ImportError: import c32 as c
import numpy as np,cv2,random,json
from itertools import product
from pathlib import Path

def main():
 p=np.array(list(product(range(44,213,24),(112,144),(112,144))),np.uint8);c.P=cv2.cvtColor(p.reshape(-1,1,3),cv2.COLOR_YCrCb2RGB).reshape(-1,3).astype(float)
 rows=[]
 for g in (96,192):
  j=(g-16)**2*5//2040;raw=random.Random(36001+g).randbytes(j*223-32);im=c.encode(g,raw);n=len(im);_,_,cells=c.V.layout(g);coords=np.array(cells[:408*j])+4
  def sample(x):
   a=x.reshape(n//8,8,n//8,8,3).transpose(0,2,1,3,4)[:,:,2:6,2:6].mean((2,3));v=a[coords[:,0],coords[:,1]];d=((v[:,None]-c.P)**2).sum(2);s=d.argmin(1);ds=np.sort(d,axis=1);return np.packbits(((s[:,None]>>np.arange(4,-1,-1))&1).ravel()),np.repeat(ds[:,1]-ds[:,0],5).reshape(-1,8).min(1)
  ref,_=sample(im)
  for o in (0,3,7):
   x=cv2.copyMakeBorder(im,o,8,o,8,cv2.BORDER_CONSTANT,value=(255,255,255));_,b=cv2.imencode('.jpg',x[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,20]);x=cv2.imdecode(b,1)[o:o+n,o:o+n,::-1];obs,conf=sample(x);counts=[];hits=[];oracle=[]
   for i in range(j):
    a=obs[i::j];t=ref[i::j];err=np.flatnonzero(a!=t);counts.append(len(err));hits.append(int(np.isin(np.argsort(conf[i::j],kind='stable')[:32],err).sum()))
    if len(err)<=32:oracle.append(c.dec(bytes(a),32,err)==bytes(t))
    else:oracle.append(False)
   row=dict(g=g,offset=o,errors=counts,top32_hits=hits,oracle_blocks=sum(oracle),blocks=j);rows.append(row);print(g,o,min(counts),max(counts),sum(counts),sum(hits),sum(oracle),j,flush=True)
 Path(__file__).with_name('oracle-results.json').write_text(json.dumps(rows))
if __name__=='__main__':main()
