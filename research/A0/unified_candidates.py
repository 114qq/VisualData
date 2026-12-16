"""Experimental aligned RGB decoder; no arbitrary photo localization."""
import hashlib, struct, math
import numpy as np
import verify as V
from check import dec
from itertools import product
import cv2
RGB=np.array(list(product((32,96,160,224),(32,96,160,224),(32,224))),float)
YCC=cv2.cvtColor(np.array(list(product(range(44,213,24),(112,144),(112,144))),np.uint8).reshape(-1,1,3),cv2.COLOR_YCrCb2RGB).reshape(-1,3).astype(float)
def candidates(im):
 if im.dtype!=np.uint8 or im.ndim!=3 or im.shape[2]!=3 or im.shape[0]!=im.shape[1] or im.shape[0]>1600 or im.shape[0]%8:raise ValueError('shape')
 g=im.shape[0]//8-8
 if g not in (64,96,128,192):raise ValueError('grid')
 n=g+8; m,slots,cells=V.layout(g); results=set()
 for rot in range(4):
  a=np.rot90(im,rot).reshape(n,8,n,8,3).transpose(0,2,1,3,4)[4:-4,4:-4,2:6,2:6].mean((2,3)); b=a.mean(2)>127
  raw=[int(b[y,x]) for y,x in slots[:336]]; h=V.unbits([int(sum(raw[i+112*k] for k in range(3))>=2) for i in range(112)])
  magic,rev,method,gg,bits,p,l,crc=struct.unpack('>HBBHBBIH',h)
  if (magic,rev,gg)!=(0x5644,0,g) or V.crc(h[:12])!=crc:continue
  if (method,bits) == (1,1) and p in (1,3):
   j,s,k=V.params(g,p); streams=[V.unbits([int(b[y,x]) for y,x in cells[:s*8]])]; streams=[bytes(t[k*i%s] for i in range(s)) for t in streams]
  elif (method,bits,p)==(32,5,1) and g in (96,192):
   j=len(cells)*5//2040; v=np.array([a[y,x] for y,x in cells[:408*j]]); streams=[np.packbits((((((v[:,None]-pal)**2).sum(2).argmin(1))[:,None]>>np.arange(4,-1,-1))&1).ravel()).tobytes() for pal in (RGB,YCC)]
  else:continue
  if l>223*j-32:continue
  for t in streams:
   try:f=b''.join(dec(t[i::j],32)[:223] for i in range(j))
   except ValueError:continue
   if f[l:l+32]==hashlib.sha256(f[:l]).digest() and not any(f[l+32:]):results.add(f[:l])
 return results

def decode(im):
 results=candidates(im)
 if len(results)!=1:raise ValueError("no unique verified payload")
 return results.pop()
