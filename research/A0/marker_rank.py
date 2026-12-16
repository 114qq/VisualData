import cv2 as cv
import numpy as np
import unified_candidates as unified
from itertools import combinations

def decode_scene(im, budget=840, stats=None):
    if stats is None: stats={}
    stats.update(groups=0, warps=0, first=None)
    if budget<0: raise ValueError("budget")
    if im.dtype != np.uint8 or im.ndim != 3 or im.shape[2] != 3 or not im.shape[0] or not im.shape[1] or im.shape[0]*im.shape[1]>4000000:
        return 'INVALID', None
    gray=cv.cvtColor(im,cv.COLOR_RGB2GRAY)
    _,bw=cv.threshold(gray,0,255,cv.THRESH_BINARY_INV|cv.THRESH_OTSU)
    contours,h=cv.findContours(bw,cv.RETR_TREE,cv.CHAIN_APPROX_SIMPLE)
    pts=[]
    if h is not None:
        for i,q in enumerate(contours):
            child=h[0,i,2]
            if child<0 or h[0,child,2]<0: continue
            a=cv.contourArea(q); b=cv.contourArea(contours[child]); d=cv.contourArea(contours[h[0,child,2]])
            if a<100 or not .3<b/a<.8 or not .08<d/a<.4: continue
            p=cv.approxPolyDP(q,.04*cv.arcLength(q,True),True)
            if len(p)==4 and cv.isContourConvex(p): pts.append((a,p.reshape(4,2).mean(0)))
    if len(pts)>10: return 'SEARCH_INCOMPLETE', None
    if len(pts)<4: return 'NOT_FOUND', None
    results=set()
    ranked=[]
    for group in combinations(sorted(pts,key=lambda z:-z[0]),4):
        centers=np.array([p for _,p in group],np.float32)
        mid=centers.mean(0); centers=centers[np.argsort(np.arctan2(centers[:,1]-mid[1],centers[:,0]-mid[0]))]
        if not cv.isContourConvex(centers): continue
        areas=[a for a,_ in group]
        edges=np.linalg.norm(centers-np.roll(centers,1,axis=0),axis=1)
        if min(edges)<1: continue
        score=np.log(max(areas)/min(areas))+np.log(max(edges)/min(edges))
        ranked.append((score,centers))
    stats["groups"]=len(ranked)
    for _,centers in sorted(ranked,key=lambda x:x[0]):
        for g in (64,96,128,192):
            if stats["warps"]>=budget: return "SEARCH_INCOMPLETE", None
            stats["warps"]+=1
            n=g+8; t=np.float32([[7.5,7.5],[n-7.5,7.5],[n-7.5,n-7.5],[7.5,n-7.5]])*8-.5
            H=cv.getPerspectiveTransform(centers,t)
            z=cv.warpPerspective(im,H,(n*8,n*8),borderValue=(255,255,255))
            results.update(unified.candidates(z))
            if results and stats["first"] is None: stats["first"]=stats["warps"]
            if len(results)>1: return 'AMBIGUOUS', None
    if not results: return 'NOT_FOUND', None
    return 'VERIFIED', results.pop()
