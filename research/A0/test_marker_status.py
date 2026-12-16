import marker_status as ms, verify as V, numpy as np, json

def code(raw):
 m=np.array([list(map(int,r)) for r in V.encode(64,3,raw)['matrix']],np.uint8)*255
 return np.repeat(np.repeat(np.repeat(m[:,:,None],3,2),8,0),8,1)
def marker(z,y,x,s):
 z[y:y+7*s,x:x+7*s]=0; z[y+s:y+6*s,x+s:x+6*s]=255; z[y+2*s:y+5*s,x+2*s:x+5*s]=0
raw=b'VD independent marker 20261216'; im=code(raw)
def test(name,z,expected,payload=None):
 status,out=ms.decode_scene(z); ok=(status,out)==(expected,payload)
 print(json.dumps(dict(case=name,status=status,expected=expected,pass_=ok)),flush=True); assert ok
for count in range(4):
 z=np.full((1200,1200,3),190,np.uint8); z[312:888,312:888]=im
 for y,x in [(35,35),(35,1000),(1000,35)][:count]:marker(z,y,x,12)
 test(str(count),z,'VERIFIED' if count<3 else 'SEARCH_INCOMPLETE',raw if count<3 else None)
z=np.full((800,1400,3),190,np.uint8); z[100:676,40:616]=code(b'first payload'); z[100:676,780:1356]=code(b'second payload')
test('two-codes',z,'SEARCH_INCOMPLETE')
test('blank',np.full((800,800,3),255,np.uint8),'NOT_FOUND')
test('invalid',np.zeros((0,0,3),np.uint8),'INVALID')
