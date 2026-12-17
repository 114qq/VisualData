import cv2 as cv, numpy as np, json, itertools
from header_preflight import sparse_bits,full_bits
from fixed_preflight import fixed_bits
cv.setNumThreads(1)
for g,width,seed in itertools.product((64,96,128,192),(480,360,240),(92001,92002,92003,92004,93001,93002,93003,93004)):
    im=np.random.default_rng(seed).integers(0,256,(900,1000,3),dtype=np.uint8)
    n=(g+8)*8
    src=np.float32([[500-width/2,150],[500+width/2,150],[788,788],[212,788]])
    dst=np.float32([[59.5,59.5],[n-60.5,59.5],[n-60.5,n-60.5],[59.5,n-60.5]])
    H=cv.getPerspectiveTransform(src,dst)
    z=cv.warpPerspective(im,H,(n,n),borderValue=(255,255,255))
    ref=[full_bits(z,g,r) for r in range(4)]
    old=sum(int(np.count_nonzero(sparse_bits(im,H,g,r)!=ref[r])) for r in range(4))
    fixed=sum(int(np.count_nonzero(fixed_bits(im,H,g,r)!=ref[r])) for r in range(4))
    print(json.dumps(dict(g=g,width=width,seed=seed,old=old,fixed=fixed)),flush=True)
