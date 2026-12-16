import unified_geometry as geo, unified as u, verify as V, numpy as np, cv2 as cv, json
raw=b'VD geometry pilot'; g=96
m=np.array([list(map(int,r)) for r in V.encode(g,3,raw)['matrix']],np.uint8)*255
im=np.repeat(np.repeat(m,8,0),8,1); im=np.repeat(im[:,:,None],3,2)
scene=np.full((1300,1300,3),190,np.uint8); scene[234:1066,234:1066]=im
rng=np.random.default_rng(90193)
def marker(z,y,x,s):
 z[y:y+7*s,x:x+7*s]=0; z[y+s:y+6*s,x+s:x+6*s]=255; z[y+2*s:y+5*s,x+2*s:x+5*s]=0
cases=[('clean',scene,raw),('blank',np.full_like(scene,255),None),('noise',rng.integers(0,256,scene.shape,dtype=np.uint8),None)]
z=scene.copy(); z[234:322,234:322]=190; cases.append(('missing-marker',z,raw))
z=scene.copy(); marker(z,20,20,12); cases.append(('large-distractor',z,raw))
z=np.full_like(scene,190)
for y,x in [(100,100),(100,1000),(1000,100),(1000,1000)]:marker(z,y,x,8)
cases.append(('fake-markers',z,None))
for name,z,expected in cases:
 try: out=geo.decode_scene(z); status='exact' if expected is not None and out==expected else 'wrong'
 except ValueError: status='reject'
 print(json.dumps(dict(case=name,status=status,expected='exact' if expected is not None else 'reject')),flush=True)
