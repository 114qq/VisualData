import cv2 as cv
import numpy as np
from header_preflight import coordinates

def fixed_bits(im,H,g,rot):
    x,y=coordinates(g,rot)
    _,inv=cv.invert(H)
    den=inv[2,0]*x+inv[2,1]*y+inv[2,2]
    scale=np.divide(32.,den,out=np.zeros_like(den),where=den!=0)
    qx=np.rint((inv[0,0]*x+inv[0,1]*y+inv[0,2])*scale).astype(np.int64)
    qy=np.rint((inv[1,0]*x+inv[1,1]*y+inv[1,2])*scale).astype(np.int64)
    xy=np.stack((np.clip(qx>>5,-32768,32767),np.clip(qy>>5,-32768,32767)),axis=-1).astype(np.int16)
    frac=(((qy&31)<<5)|(qx&31)).astype(np.uint16)
    a=cv.remap(im,xy,frac,cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT,borderValue=(255,255,255))
    return a.mean(1).mean(1)>127
