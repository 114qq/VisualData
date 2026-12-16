import unified_geometry as geo, unified as u, c32 as c, verify as V, numpy as np, cv2 as cv, json
for mode in ('binary','rgb','ycc'):
 raw=b'VD geometry pilot'; g=96
 if mode=='binary':
  m=np.array([list(map(int,r)) for r in V.encode(g,3,raw)['matrix']],np.uint8)*255; im=np.repeat(np.repeat(m,8,0),8,1); im=np.repeat(im[:,:,None],3,2)
 else:
  c.P=u.RGB if mode=='rgb' else u.YCC; im=c.encode(g,raw)
 n=len(im); src=np.float32([[0,0],[n-1,0],[n-1,n-1],[0,n-1]])
 for angle,warp in ((0,0),(17,0),(23,25)):
  dst=(src-(n-1)/2)@np.array([[np.cos(np.deg2rad(angle)),np.sin(np.deg2rad(angle))],[-np.sin(np.deg2rad(angle)),np.cos(np.deg2rad(angle))]])+650; dst[1]+=[-warp,warp]; dst[2]+=[warp,-warp]
  z=cv.warpPerspective(im,cv.getPerspectiveTransform(src,dst.astype(np.float32)),(1300,1300),borderValue=(190,190,190))
  try: out=geo.decode_scene(z); status='exact' if out==raw else 'wrong'
  except ValueError: status='reject'
  print(json.dumps(dict(mode=mode,angle=angle,warp=warp,status=status)),flush=True)
