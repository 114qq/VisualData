import json, time
import cv2 as cv
import numpy as np
import verify as V
import marker_rank as baseline
import marker_rank_preflight as candidate
from header_hint import inspect_header
from p026_c32 import encode as encode_c32

cv.setNumThreads(1)
RAW=b'P02.6.5 conservative preflight 20261217'
C32_RAW=b'C32 full-scene fallback 20261217'

def binary_code(raw=RAW, corrupt_header=False):
    matrix=[list(map(int,r)) for r in V.encode(64,3,raw)['matrix']]
    if corrupt_header:
        _, slots, _=V.layout(64)
        for index in (0,112,224):
            y,x=slots[index]
            matrix[y+4][x+4]^=1
    m=np.array(matrix,np.uint8)*255
    return np.repeat(np.repeat(np.repeat(m[:,:,None],3,2),8,0),8,1)

def marker(z,y,x,s):
    z[y:y+7*s,x:x+7*s]=0
    z[y+s:y+6*s,x+s:x+6*s]=255
    z[y+2*s:y+5*s,x+2*s:x+5*s]=0

def scene_with_distractors(count):
    z=np.full((1000,1000,3),190,np.uint8)
    z[212:788,212:788]=binary_code()
    for y,x in [(30,30),(30,900),(900,30),(900,900)][:count]: marker(z,y,x,8)
    return z

def perspective(width):
    im=binary_code()
    src=np.float32([[0,0],[575,0],[575,575],[0,575]])
    dst=np.float32([[500-width/2,150],[500+width/2,150],[788,788],[212,788]])
    return cv.warpPerspective(im,cv.getPerspectiveTransform(src,dst),(1000,1000),borderValue=(190,190,190))

def dual_scene():
    z=np.full((800,1400,3),190,np.uint8)
    def code(raw):
        m=np.array([list(map(int,r)) for r in V.encode(64,3,raw)['matrix']],np.uint8)*255
        return np.repeat(np.repeat(np.repeat(m[:,:,None],3,2),8,0),8,1)
    z[100:676,40:616]=code(b'first payload')
    z[100:676,780:1356]=code(b'second payload')
    return z

def c32_scene():
    z=np.full((1200,1200,3),190,np.uint8)
    code=encode_c32(96,C32_RAW)
    z[184:1016,184:1016]=code
    return z

def evaluate(name, im, expected, payload=RAW):
    rows=[]
    for label,fn in [('baseline',baseline.decode_scene),('preflight',candidate.decode_scene)]:
        stats={}; t=time.monotonic()
        status,out=fn(im,stats=stats)
        elapsed=time.monotonic()-t
        exact=(out==payload) if out is not None and expected=='VERIFIED' else None
        passed=(status==expected and (expected!='VERIFIED' or exact is True))
        rows.append(dict(case=name,impl=label,status=status,expected=expected,exact=exact,
                         pass_=passed,seconds=round(elapsed,4),**stats))
        assert passed,(name,label,status,expected,out)
    return rows

rows=[]
rows+=evaluate('clean',scene_with_distractors(0),'VERIFIED')
rows+=evaluate('two-distractors',scene_with_distractors(2),'VERIFIED')
rows+=evaluate('four-distractors',scene_with_distractors(4),'VERIFIED')
for width in (480,360,240):
    rows+=evaluate('perspective-'+str(width),perspective(width),'VERIFIED')
rows+=evaluate('two-payloads',dual_scene(),'AMBIGUOUS')
# Under a four-warp budget the baseline cannot prove uniqueness; two positive
# header hints let the experimental ordering confirm two full payloads and
# return AMBIGUOUS without relaxing the verification requirement.
for label,fn,expected in [('baseline',baseline.decode_scene,'SEARCH_INCOMPLETE'),
                          ('preflight',candidate.decode_scene,'AMBIGUOUS')]:
    stats={}; status,out=fn(dual_scene(),budget=4,stats=stats)
    assert status==expected and out is None,(label,status,expected,out)
    rows.append(dict(case='two-payloads-budget4',impl=label,status=status,expected=expected,
                     exact=None,pass_=True,**stats))
rows+=evaluate('c32-full-scene',c32_scene(),'VERIFIED',C32_RAW)
rows+=evaluate('corrupt-header',scene_with_distractors(0) if False else np.pad(binary_code(corrupt_header=True),((212,212),(212,212),(0,0)),constant_values=190),'NOT_FOUND')
rows+=evaluate('blank',np.full((800,800,3),255,np.uint8),'NOT_FOUND')

# JPEG is an additional synthetic-channel stress, not a real-camera test.
for quality in (90,75):
    scene=scene_with_distractors(0)
    ok,buf=cv.imencode('.jpg',scene,[cv.IMWRITE_JPEG_QUALITY,quality])
    assert ok
    decoded=cv.imdecode(buf,cv.IMREAD_COLOR)[:,:,::-1].copy()
    rows+=evaluate('jpeg-q'+str(quality),decoded,'VERIFIED')

# A strict warp budget must never promote a partially searched scene to VERIFIED.
for budget in (0,1,4):
    stats={}; status,out=candidate.decode_scene(scene_with_distractors(4),budget=budget,stats=stats)
    assert status=='SEARCH_INCOMPLETE' and out is None,(budget,status,out)
    rows.append(dict(case='budget-'+str(budget),impl='preflight',status=status,expected='SEARCH_INCOMPLETE',
                     exact=None,pass_=True,**stats))

# With no preflight budget, every candidate is uncertain and still gets the
# same full decoder search; this is the explicit conservative fallback path.
for name,im,expected in [('fallback-clean',scene_with_distractors(0),'VERIFIED'),
                         ('fallback-two-payloads',dual_scene(),'AMBIGUOUS')]:
    stats={}; status,out=candidate.decode_scene(im,preflight_budget=0,stats=stats)
    if expected=='VERIFIED': assert status==expected and out==RAW,(name,status,out)
    else: assert status==expected and out is None,(name,status,out)
    assert stats['preflight_calls']==0 and stats['preflight_skipped']==stats['candidates']
    rows.append(dict(case=name,impl='preflight-fallback',status=status,expected=expected,
                     exact=(out==RAW) if out is not None else None,pass_=True,**stats))

# Direct preflight checks: supported positive binary and C32 headers; invalid
# geometry stays UNCERTAIN and is never a hard reject.
binary=binary_code()
assert inspect_header(binary,np.eye(3),64)['status']=='VALID'
c32=encode_c32(96,C32_RAW)
assert inspect_header(c32,np.eye(3),96)['status']=='VALID'
assert inspect_header(binary,np.zeros((3,3)),64)['status']=='UNCERTAIN'
rows.append(dict(case='preflight-positive-binary',impl='hint',status='VALID',pass_=True))
rows.append(dict(case='preflight-positive-c32',impl='hint',status='VALID',pass_=True))
rows.append(dict(case='preflight-invalid-homography-fallback',impl='hint',status='UNCERTAIN',pass_=True))

print(json.dumps(rows,sort_keys=True))
