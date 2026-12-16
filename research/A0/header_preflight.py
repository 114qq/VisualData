"""Sparse header sampling prototype; not yet a production rejection filter."""
import cv2 as cv
import numpy as np

def slots(g):
    reserved=set()
    for y,x in [(0,0),(0,g-7),(g-7,0),(g-7,g-7)]:
        reserved.update((i,j) for i in range(max(0,y-1),min(g,y+8)) for j in range(max(0,x-1),min(g,x+8)))
    for i in range(8,g-8): reserved.update([(7,i),(i,7),(g-8,i)])
    return [(y,x) for y in range(g) for x in range(g) if (y,x) not in reserved and (y<8 or y>=g-8 or x<8 or x>=g-8)][:336]

def coordinates(g,rot):
    n=(g+8)*8
    y,x=np.array(slots(g)).T
    y=(y[:,None,None]+4)*8+np.arange(2,6)[None,:,None]+np.zeros((1,1,4),int)
    x=(x[:,None,None]+4)*8+np.arange(2,6)[None,None,:]+np.zeros((1,4,1),int)
    for _ in range(rot): y,x=x,n-1-y
    return x.reshape(336,16),y.reshape(336,16)

def sparse_bits(im,H,g,rot):
    x,y=coordinates(g,rot)
    inv=np.linalg.inv(H)
    den=inv[2,0]*x+inv[2,1]*y+inv[2,2]
    mx=((inv[0,0]*x+inv[0,1]*y+inv[0,2])/den).astype(np.float32)
    my=((inv[1,0]*x+inv[1,1]*y+inv[1,2])/den).astype(np.float32)
    a=cv.remap(im,mx,my,cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT,borderValue=(255,255,255))
    return a.mean(1).mean(1)>127

def full_bits(z,g,rot):
    n=g+8
    a=np.rot90(z,rot).reshape(n,8,n,8,3).transpose(0,2,1,3,4)[4:-4,4:-4,2:6,2:6].mean((2,3))
    y,x=np.array(slots(g)).T
    return a[y,x].mean(1)>127
