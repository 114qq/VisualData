import cv2 as cv, numpy as np, hashlib, struct, binascii, json
from header_preflight import slots,full_bits
from fixed_preflight import fixed_bits
# Independent systematic RS encoder, GF(256), primitive polynomial 0x11d.
E=[1]; L=[0]*256
for i in range(254):
 x=E[-1]*2; E.append(x^285 if x>=256 else x)
for i,x in enumerate(E): L[x]=i
E*=2
def mul(a,b):return E[L[a]+L[b]] if a and b else 0
def enc(d):
 g=[1]
 for i in range(32):
  q=[0]*(len(g)+1)
  for k,a in enumerate(g):q[k]^=a;q[k+1]^=mul(a,E[i])
  g=q
 w=list(d)+[0]*32
 for i in range(223):
  z=w[i]
  for k,a in enumerate(g):w[i+k]^=mul(z,a)
 return d+bytes(w[-32:])
def bits(b):return np.unpackbits(np.frombuffer(b,np.uint8))
RGB=np.array([(r,g,b) for r in (32,96,160,224) for g in (32,96,160,224) for b in (32,224)],np.uint8)
YCC=cv.cvtColor(np.array([(y,c,d) for y in range(44,213,24) for c in (112,144) for d in (112,144)],np.uint8).reshape(-1,1,3),cv.COLOR_YCrCb2RGB).reshape(-1,3)
cv.setNumThreads(1)
for mode in ('binary','RGB','YCC'):
 for g in (96,192):
  cells=[(y,x) for y in range(8,g-8) for x in range(8,g-8)]; y,x=np.array(cells).T
  j=len(cells)*(1 if mode=='binary' else 5)//2040
  raw=hashlib.sha256(f'{mode}/{g}'.encode()).digest(); frame=(raw+hashlib.sha256(raw).digest()).ljust(j*223,b'\0')
  blocks=[enc(frame[i:i+223]) for i in range(0,len(frame),223)]; stream=np.array([list(b) for b in blocks],np.uint8).T.ravel().tobytes(); b=bits(stream)
  a=np.full((g+8,g+8,3),255,np.uint8); h=struct.pack('>HBBHBBI',0x5644,0,1 if mode=='binary' else 32,g,1 if mode=='binary' else 5,1,len(raw));h+=struct.pack('>H',binascii.crc_hqx(h,65535))
  for (yy,xx),v in zip(slots(g),np.tile(bits(h),3)):a[yy+4,xx+4]=255*int(v)
  pal=RGB if mode=='RGB' else YCC
  v=np.repeat((b*255)[:,None],3,1) if mode=='binary' else pal[b.reshape(-1,5)@np.array([16,8,4,2,1])]
  a[y[:len(v)]+4,x[:len(v)]+4]=v; z=np.repeat(np.repeat(a,8,0),8,1); n=len(z)
  for width in (800,480,240):
   src=np.float32([[0,0],[n-1,0],[n-1,n-1],[0,n-1]]); dst=np.float32([[500-width/2,100],[500+width/2,100],[900,900],[100,900]])
   F=cv.getPerspectiveTransform(src,dst); H=cv.getPerspectiveTransform(dst,src); im=cv.warpPerspective(z,F,(1000,1000),borderValue=(255,255,255)); w=cv.warpPerspective(im,H,(n,n),borderValue=(255,255,255)); q=w.reshape(g+8,8,g+8,8,3).transpose(0,2,1,3,4)[4:-4,4:-4,2:6,2:6].mean((2,3)); v=q[y[:len(v)],x[:len(v)]]
   bb=(v.mean(1)>127) if mode=='binary' else (((((v[:,None]-pal)**2).sum(2).argmin(1))[:,None]>>np.arange(4,-1,-1))&1).ravel()
   out=np.packbits(bb).tobytes(); f=b''.join(out[i::j][:223] for i in range(j)); print(json.dumps(dict(mode=mode,g=g,width=width,header_diff=int(np.count_nonzero(full_bits(w,g,0)!=fixed_bits(im,H,g,0))),symbol_errors=sum(a!=b for a,b in zip(out,stream)),sha_ok=f[:32]==raw and f[32:64]==hashlib.sha256(raw).digest() and not any(f[64:]))))
