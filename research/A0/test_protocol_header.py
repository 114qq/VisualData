import itertools,struct,binascii,json
import cv2 as cv,numpy as np
from header_preflight import slots,full_bits
from fixed_preflight import fixed_bits

def header(g,m,p,l):
    h=struct.pack('>HBBHBBI',0x5644,0,m,g,1 if m==1 else 5,p,l)
    return h+struct.pack('>H',binascii.crc_hqx(h,65535))
def recover(b):
    return np.packbits(b.reshape(3,112).sum(0)>=2).tobytes()

def main():
    cv.setNumThreads(1)
    for g,m,p in [(g,1,p) for g in (64,96,128,192) for p in (1,3)]+[(g,32,1) for g in (96,192)]:
        for width,rot,damage in itertools.product((480,240),range(4),(0,1,2)):
            h=header(g,m,p,10); bits=np.tile(np.unpackbits(np.frombuffer(h,np.uint8)),3)
            for k in range(damage):bits[k*112]^=1
            n=(g+8)*8; a=np.full((g+8,g+8,3),255,np.uint8)
            for (y,x),b in zip(slots(g),bits):a[y+4,x+4]=255*int(b)
            z=np.rot90(np.repeat(np.repeat(a,8,0),8,1),rot).copy()
            dst=np.float32([[500-width/2,150],[500+width/2,150],[788,788],[212,788]])
            src=np.float32([[0,0],[n-1,0],[n-1,n-1],[0,n-1]])
            F=cv.getPerspectiveTransform(src,dst); im=cv.warpPerspective(z,F,(1000,900),borderValue=(255,255,255)); H=cv.getPerspectiveTransform(dst,src)
            w=cv.warpPerspective(im,H,(n,n),borderValue=(255,255,255)); r=(-rot)%4
            b=full_bits(w,g,r); f=fixed_bits(im,H,g,r)
            print(json.dumps(dict(g=g,m=m,p=p,width=width,rot=rot,damage=damage,diff=int(np.count_nonzero(b!=f)),full=recover(b)==h,fixed=recover(f)==h)))
if __name__=='__main__':main()
