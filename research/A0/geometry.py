import cv2 as c,numpy as np,itertools,json
from pathlib import Path
import experiment as E

def locate(im):
 _,bw=c.threshold(im,0,255,c.THRESH_BINARY_INV|c.THRESH_OTSU)
 contours,h=c.findContours(bw,c.RETR_TREE,c.CHAIN_APPROX_SIMPLE)
 pts=[]
 if h is None:return pts
 for i,q in enumerate(contours):
  child=h[0,i,2]
  if child<0 or h[0,child,2]<0:continue
  a=c.contourArea(q); b=c.contourArea(contours[child]); d=c.contourArea(contours[h[0,child,2]])
  if a<100 or not .3<b/a<.8 or not .08<d/a<.4:continue
  p=c.approxPolyDP(q,.04*c.arcLength(q,True),True)
  if len(p)!=4 or not c.isContourConvex(p):continue
  pts.append((a,p.reshape(4,2).astype('float32')))
 return sorted(pts,key=lambda x:-x[0])[:12]

def read(im):
 pts=locate(im)
 for group in itertools.combinations(pts,4):
  centers=np.array([p.mean(0) for _,p in group]); mid=centers.mean(0); order=np.argsort(np.arctan2(*(centers-mid)[:,::-1].T)); centers=centers[order]
  if not c.isContourConvex(centers):continue
  for g in (64,96,128,192):
   n=g+8;k=6; t=np.array([[7.5,7.5],[n-7.5,7.5],[n-7.5,n-7.5],[7.5,n-7.5]],np.float32)*k
   H=c.getPerspectiveTransform(centers,t); z=c.warpPerspective(im,H,(n*k,n*k),borderValue=255)
   lo,hi=np.percentile(z,[10,90]); z=np.clip((z.astype(float)-lo)*255/max(hi-lo,1),0,255).astype('uint8')
   m=E.sample(z,g)
   for r in range(4):
    try:return E.decode(np.rot90(m,r)),len(pts)
    except ValueError:pass
 return None,len(pts)

def main():
 root=Path(__file__).parent; (root/'images').mkdir(exist_ok=True); records=[]
 for p in (1,3):
  d=b'VisualData A1.2'; m=np.array([list(map(int,x)) for x in E.V.encode(96,p,d)['matrix']],np.int8); im=E.render(m,6); n=len(im); src=np.float32([[0,0],[n-1,0],[n-1,n-1],[0,n-1]])
  for name,angle,warp,light,blur in [('clean',0,0,0,0),('rot17',17,0,0,0),('rot43',43,0,0,0),('rot117',117,0,0,0),('perspective',0,60,0,0),('light',0,0,1,0),('blur',0,0,0,2),('combined',23,45,1,1)]:
   dst=src-n/2; dst=dst@np.array([[np.cos(np.deg2rad(angle)),np.sin(np.deg2rad(angle))],[-np.sin(np.deg2rad(angle)),np.cos(np.deg2rad(angle))]]);dst+=550;dst[1]+=[-warp,warp];dst[2]+=[warp,-warp];H=c.getPerspectiveTransform(src,dst.astype('float32')); z=c.warpPerspective(im,H,(1100,1100),borderValue=190)
   if light:z=(z.astype(float)*(.55+.4*np.arange(1100)/1099)+20).clip(0,255).astype('uint8')
   if blur:z=c.GaussianBlur(z,(0,0),blur)
   out,count=read(z); path=root/'images'/f'{p}-{name}.png';c.imwrite(str(path),z);records.append(dict(profile=p,case=name,exact=out==d,candidates=count));print(records[-1],flush=True)
 (root/'results-A12.json').write_text(json.dumps(records,indent=2))
if __name__=='__main__':main()
