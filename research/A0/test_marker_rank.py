import marker_rank as mg, verify as V, numpy as np, cv2 as cv, json, time

def code(raw):
 m=np.array([list(map(int,r)) for r in V.encode(64,3,raw)['matrix']],np.uint8)*255
 return np.repeat(np.repeat(np.repeat(m[:,:,None],3,2),8,0),8,1)
def marker(z,y,x,s):
 z[y:y+7*s,x:x+7*s]=0; z[y+s:y+6*s,x+s:x+6*s]=255; z[y+2*s:y+5*s,x+2*s:x+5*s]=0
raw=b'grouping holdout 20261216'; im=code(raw)
def run(name,z,expected):
 t=time.monotonic(); stats={}; status,out=mg.decode_scene(z,stats=stats)
 print(json.dumps(dict(case=name,status=status,expected=expected,exact=out==raw if out is not None else None,seconds=round(time.monotonic()-t,3),**stats)),flush=True)
for count in (2,4):
 z=np.full((1000,1000,3),190,np.uint8); z[212:788,212:788]=im
 for y,x in [(30,30),(30,900),(900,30),(900,900)][:count]:marker(z,y,x,8)
 run('same-size-'+str(count),z,'VERIFIED')
for width in (480,360,240):
 src=np.float32([[0,0],[575,0],[575,575],[0,575]])
 dst=np.float32([[500-width/2,150],[500+width/2,150],[788,788],[212,788]])
 z=cv.warpPerspective(im,cv.getPerspectiveTransform(src,dst),(1000,1000),borderValue=(190,190,190))
 run('perspective-'+str(width),z,'VERIFIED')
z=np.full((800,1400,3),190,np.uint8); z[100:676,40:616]=im; z[200:632,850:1282]=cv.resize(code(b'other payload'),(432,432),interpolation=cv.INTER_NEAREST)
run('mixed-size-two',z,'AMBIGUOUS')

for budget in (0,1,4):
 stats={}; status,out=mg.decode_scene(z,budget=budget,stats=stats)
 print(json.dumps(dict(case="budget",budget=budget,status=status,output=out is not None,**stats)),flush=True)
