import cv2 as c,numpy as np,itertools,collections,json,hashlib,time,qrcode
from pathlib import Path
import geometry as old,experiment as E

def norm(p):
 p=np.asarray(p,float); m=p.mean(0); s=np.sqrt(2)/np.mean(np.linalg.norm(p-m,axis=1)); T=np.array([[s,0,-s*m[0]],[0,s,-s*m[1]],[0,0,1]]); return (p-m)*s,T

def dlt(p,q):
 p,T=norm(p);q,U=norm(q); A=[]
 for (x,y),(u,v) in zip(p,q): A.extend([[-x,-y,-1,0,0,0,u*x,u*y,u],[0,0,0,-x,-y,-1,v*x,v*y,v]])
 _,_,V=np.linalg.svd(A,full_matrices=True); H=np.linalg.inv(U)@V[-1].reshape(3,3)@T;return H/H[2,2]

def read(im,initial=False):
 failures=collections.Counter(); pts=old.locate(im)
 if len(pts)<4:
  for scale in (.75,.5):
   for a,p in old.locate(c.resize(im,None,fx=scale,fy=scale)):
    p=p/scale
    if all(np.linalg.norm(p.mean(0)-q.mean(0))>10 for _,q in pts):pts.append((a/scale**2,p))
 if len(pts)<4:return None,{'locator':1}
 for group in itertools.islice(itertools.combinations(pts[:8],4),12):
  centers=np.array([p.mean(0) for _,p in group]); order=np.argsort(np.arctan2(*(centers-centers.mean(0))[:,::-1].T)); centers=centers[order]
  if not c.isContourConvex(centers):continue
  for g in (96,64,128,192):
   n=g+8;k=6;t=np.array([[7.5,7.5],[n-7.5,7.5],[n-7.5,n-7.5],[7.5,n-7.5]])*k
   H=dlt(centers,t); pp=[];qq=[]
   for idx,target in zip(order,t):
    p=group[idx][1].copy(); c.cornerSubPix(im,p,(3,3),(-1,-1),(c.TERM_CRITERIA_EPS|c.TERM_CRITERIA_MAX_ITER,20,.03)); projected=c.perspectiveTransform(p[None],H)[0]; corners=target+np.array([[-21,-21],[21,-21],[21,21],[-21,21]]); perm=min(itertools.permutations(range(4)),key=lambda a:np.sum((projected[list(a)]-corners)**2));pp.extend(p[list(perm)]);qq.extend(corners)
   R,mask=c.findHomography(np.array(pp),np.array(qq),c.RANSAC,3.0,maxIters=200); fits=[H]
   if R is not None and mask.sum()>=8:fits.insert(0,dlt(np.array(pp)[mask.ravel()>0],np.array(qq)[mask.ravel()>0]))
   for F in fits:
    z=c.warpPerspective(im,F,(n*k,n*k),borderValue=255); cells=z.reshape(n,k,n,k).transpose(0,2,1,3)[:,:,2:4,2:4]; v=np.median(cells,axis=(2,3)); lo=c.erode(v,np.ones((9,9),np.uint8));hi=c.dilate(v,np.ones((9,9),np.uint8))
    if not initial:lo=np.minimum(lo,np.percentile(v,10)+25);hi=np.maximum(hi,np.percentile(v,90)-25)
    u=(v-lo)/np.maximum(hi-lo,30); m=np.where(u<.35,0,np.where(u>.65,1,-1)).astype(np.int8)
    for rot in range(4):
     try:return E.decode(np.rot90(m,rot)),dict(failures)
     except ValueError as ex:failures[str(ex)]+=1
 return None,dict(failures)

def main():
 root=Path(__file__).parent; (root/'images').mkdir(exist_ok=True);rng=np.random.default_rng(20261212);c.setRNGSeed(20261212); d=b'VisualData A1.3'; n=624; m=np.array([list(map(int,x)) for x in E.V.encode(96,3,d)['matrix']],np.int8); vd=E.render(m,6);q=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_L,border=4,box_size=1);q.add_data(d);q.make();qr=c.resize(np.array(q.make_image().convert('L')),(n,n),interpolation=c.INTER_NEAREST); records=[]
 for i,(name,angle,warp,noise,blur,light) in enumerate([('clean',0,0,0,0,0),('rotation',43,0,0,0,0),('perspective',17,65,0,0,0),('noise',0,0,12,0,0),('blur1',0,0,0,1,0),('blur2',0,0,0,2,0),('light',0,0,0,0,1),('combined',23,45,8,1,1)]):
  bg=rng.integers(100,220,(22,22),dtype=np.uint8);bg=c.resize(bg,(900,900),interpolation=c.INTER_CUBIC); noise_map=rng.normal(0,noise,bg.shape);src=np.float32([[0,0],[n-1,0],[n-1,n-1],[0,n-1]]);a=np.deg2rad(angle);dst=(src-n/2)@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])+450;dst[1]+=[-warp,warp];dst[2]+=[warp,-warp];H=c.getPerspectiveTransform(src,dst.astype('float32'));mask=c.warpPerspective(np.ones_like(vd),H,(900,900),flags=c.INTER_NEAREST)>0
  for typ,im in [('VD',vd),('QR',qr)]:
   z=np.where(mask,c.warpPerspective(im,H,(900,900)),bg).astype(float);z=z*(.45+.5*np.arange(900)/899)+25 if light else z;z=np.clip(z+noise_map,0,255).astype('uint8');z=c.GaussianBlur(z,(0,0),blur) if blur else z;path=root/'images'/f'{name}-{typ}.png';c.imwrite(str(path),z)
   for method in (['A12','A13'] if typ=='VD' else ['QR']):
    start=time.monotonic();out,diag=old.read(z) if method=='A12' else read(z) if method=='A13' else (c.QRCodeDetector().detectAndDecode(z)[0].encode(),{}); rec=dict(case=name,method=method,exact=out==d,diagnostics=diag,seconds=time.monotonic()-start,image=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest());records.append(rec);print(rec,flush=True)
 (root/'results-A13.json').write_text(json.dumps(dict(seed=20261212,qr_version=q.version,opencv=c.__version__,numpy=np.__version__,records=records),indent=2))
if __name__=='__main__':main()
