import geometry_ablation as ga, verify as V, numpy as np, cv2 as cv, json, time
cv.setNumThreads(1)
raw=b'grouping holdout 20261216'
m=np.array([list(map(int,r)) for r in V.encode(64,3,raw)['matrix']],np.uint8)*255
im=np.repeat(np.repeat(np.repeat(m[:,:,None],3,2),8,0),8,1)
for width in (480,360,240):
 src=np.float32([[0,0],[575,0],[575,575],[0,575]])
 dst=np.float32([[500-width/2,150],[500+width/2,150],[788,788],[212,788]])
 z=cv.warpPerspective(im,cv.getPerspectiveTransform(src,dst),(1000,1000),borderValue=(190,190,190))
 for name,a,e in [('A',True,True),('B',False,True),('C',True,False),('D',False,False)]:
  stats={}; t=time.monotonic(); status,out=ga.decode_scene(z,a,e,stats)
  print(json.dumps(dict(width=width,mode=name,status=status,exact=out==raw,**stats,seconds=round(time.monotonic()-t,4))),flush=True)
