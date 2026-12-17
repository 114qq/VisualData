import cv2 as cv, numpy as np, json, struct, hashlib
from pathlib import Path
from header_preflight import slots, sparse_bits, full_bits
from fixed_preflight import fixed_bits
cv.setNumThreads(1)

def crc16(data):
    crc=0xffff
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc=((crc<<1)^0x1021)&0xffff if crc&0x8000 else (crc<<1)&0xffff
    return crc

def capacity(g):
    j=((g-16)**2)//2040
    return 223*j-32

def make_code(g, profile, length, corrupt_crc=False):
    prefix=struct.pack('>HBBHBBI',0x5644,0,1,g,1,profile,length)
    head=prefix+struct.pack('>H',crc16(prefix))
    bits=np.unpackbits(np.frombuffer(head,dtype=np.uint8)).copy()
    if corrupt_crc: bits[-1]^=1
    grid=np.ones((g+8,g+8),np.uint8)*255
    yy,xx=np.array(slots(g)).T
    for i,(y,x) in enumerate(zip(yy[:336],xx[:336])):
        grid[y+4,x+4]=255 if bits[i%112] else 0
    image=np.repeat(np.repeat(np.repeat(grid,8,0),8,1)[:,:,None],3,2)
    return image,np.tile(bits,3)

def header_valid(sampled,g):
    votes=(sampled.reshape(3,112).sum(0)>=2).astype(np.uint8)
    raw=np.packbits(votes).tobytes()
    magic,rev,method,gg,bits,profile,length,crc=struct.unpack('>HBBHBBIH',raw)
    return (magic==0x5644 and rev==0 and method==1 and gg==g and bits==1
            and profile in (1,3) and length<=capacity(g) and crc==crc16(raw[:12]))

cases=[]
for g in (64,96,128,192):
    cap=capacity(g)
    for profile in (1,3):
        for length in (0,17,cap):
            for seed in (94001,94002):
                for skew in (0,35):
                    cases.append((g,profile,length,seed,skew,False,'valid'))
        cases.append((g,profile,cap+1,94001,0,False,'oversize'))
        cases.append((g,profile,17,94001,0,True,'bad-crc'))

rows=[]
for g,profile,length,seed,skew,corrupt,label in cases:
    code,expected=make_code(g,profile,length,corrupt)
    N=code.shape[0]; W=1500; Hh=1250; dx=seed%37
    src=np.float32([[180+dx,110],[1280,150+skew],[1320-skew,1080],[120,1050-dx]])
    dst=np.float32([[0,0],[N-1,0],[N-1,N-1],[0,N-1]])
    H=cv.getPerspectiveTransform(src,dst)
    for rot in range(4):
        oriented=np.ascontiguousarray(np.rot90(code,-rot))
        canvas=cv.warpPerspective(oriented,np.linalg.inv(H),(W,Hh),flags=cv.INTER_LINEAR,borderValue=(255,255,255))
        rect=cv.warpPerspective(canvas,H,(N,N),flags=cv.INTER_LINEAR,borderValue=(255,255,255))
        ref=full_bits(rect,g,rot)
        fixed=fixed_bits(canvas,H,g,rot)
        sparse=sparse_bits(canvas,H,g,rot)
        fixed_diff=int(np.count_nonzero(fixed!=ref))
        sparse_diff=int(np.count_nonzero(sparse!=ref))
        expected_diff=int(np.count_nonzero(ref!=expected))
        valid=header_valid(fixed,g)
        expected_valid=(label=='valid')
        rows.append(dict(g=g,profile=profile,length=length,seed=seed,skew=skew,rot=rot,case=label,
                         fixed_diff=fixed_diff,sparse_diff=sparse_diff,expected_diff=expected_diff,
                         header_valid=valid,expected_valid=expected_valid,pass_=(fixed_diff==0 and expected_diff==0 and valid==expected_valid)))

out=Path(__file__).with_name('fixed-header-results.jsonl')
with open(out,'w') as f:
    for row in rows:f.write(json.dumps(row,separators=(',',':'))+'\n')
summary=dict(rows=len(rows),fixed_diff=sum(r['fixed_diff'] for r in rows),sparse_diff=sum(r['sparse_diff'] for r in rows),expected_diff=sum(r['expected_diff'] for r in rows),valid_headers=sum(r['header_valid'] for r in rows),expected_valid=sum(r['expected_valid'] for r in rows),passed=sum(r['pass_'] for r in rows),all_pass=all(r['pass_'] for r in rows))
print('SUMMARY',json.dumps(summary),flush=True)
print('SHA256',hashlib.sha256(out.read_bytes()).hexdigest(),flush=True)
