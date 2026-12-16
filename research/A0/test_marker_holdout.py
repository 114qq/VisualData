import marker_fusion as mf, unified_geometry as base, verify as V, numpy as np, json, time

def code(raw):
 m=np.array([list(map(int,r)) for r in V.encode(64,3,raw)['matrix']],np.uint8)*255
 return np.repeat(np.repeat(np.repeat(m[:,:,None],3,2),8,0),8,1)
def marker(z,y,x,s):
 z[y:y+7*s,x:x+7*s]=0; z[y+s:y+6*s,x+s:x+6*s]=255; z[y+2*s:y+5*s,x+2*s:x+5*s]=0
raw=b'VD independent marker 20261216'; im=code(raw)
for count in range(4):
 z=np.full((1200,1200,3),190,np.uint8); z[312:888,312:888]=im
 for y,x in [(35,35),(35,1000),(1000,35)][:count]:marker(z,y,x,12)
 row={'distractors':count}
 for name,fn in [('base',base.decode_scene),('fusion',mf.decode_scene)]:
  t=time.monotonic()
  try: out=fn(z); status='exact' if out==raw else 'wrong'
  except ValueError:status='reject'
  row[name]=status;row[name+'_seconds']=round(time.monotonic()-t,3)
 print(json.dumps(row),flush=True)
z=np.full((800,1400,3),190,np.uint8); z[100:676,40:616]=code(b'first payload'); z[100:676,780:1356]=code(b'second payload')
try: out=mf.decode_scene(z); status='accepted'; payload=out.hex()
except ValueError: status='reject'; payload=None
print(json.dumps(dict(case='two-codes',status=status,payload=payload)),flush=True)
