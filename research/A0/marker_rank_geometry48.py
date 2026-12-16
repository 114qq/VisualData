"""P02.6.5 exploratory 48-case geometric rank experiment.
Geometry-only: no raster detection, homography decoding, RS, or payload recovery.
Synthetic marker areas are computed from projected 56px squares; distractors are synthetic.
"""
import itertools
import json
import math
import random
import cv2
import numpy as np

WIDTHS = (480, 360, 240)
DISTRACTORS = (0, 2, 4, 6)
SEEDS = (91001, 91002, 91003, 91004)
SRC = np.float32([[0, 0], [575, 0], [575, 575], [0, 575]])
TRUE_CENTERS = [(60, 60), (516, 60), (516, 516), (60, 516)]

def project(width):
    dst = np.float32([[500-width/2, 150], [500+width/2,150], [788,788], [212,788]])
    H = cv2.getPerspectiveTransform(SRC, dst)
    markers = []
    for x,y in TRUE_CENTERS:
        corners=np.float32([[x-28,y-28],[x+28,y-28],[x+28,y+28],[x-28,y+28]])
        warped=cv2.perspectiveTransform(corners[None], H)[0]
        markers.append((float(cv2.contourArea(warped)),warped.mean(axis=0)))
    return markers

def ordered_geometry(group):
    centers=np.array([p for a,p in group],np.float32)
    mid=centers.mean(axis=0)
    centers=centers[np.argsort(np.arctan2(centers[:,1]-mid[1],centers[:,0]-mid[0]))]
    if not cv2.isContourConvex(centers):return None
    edges=np.linalg.norm(centers-np.roll(centers,1,axis=0),axis=1)
    if min(edges)<1:return None
    areas=[a for a,p in group]
    ar=max(areas)/min(areas);er=max(edges)/min(edges)
    return float(math.log(ar)+math.log(er)),float(ar),float(er)

def trial(width,n,seed):
    rng=random.Random(seed+width*100+n)
    pts=project(width)
    true_ratio=ordered_geometry(pts)
    for i in range(n):
        # Independent synthetic marker-like regions in the same 1000x1000 canvas.
        # No overlap/visibility test: deliberately geometric-only.
        x=rng.uniform(35,965);y=rng.uniform(35,965)
        area=rng.uniform(0.45,1.75)*sum(a for a,p in pts)/4
        pts.append((area,np.array([x,y],np.float32)))
    ranked=[]
    for ix in itertools.combinations(range(len(pts)),4):
        geo=ordered_geometry([pts[i] for i in ix])
        if geo is None:continue
        score,ar,er=geo
        ranked.append((score,ix,ar,er))
    ranked.sort(key=lambda x:(x[0],x[1]))
    idx=next(i+1 for i,r in enumerate(ranked) if r[1]==(0,1,2,3))
    hard= sum(r[2]<=2 and r[3]<=1.6 for r in ranked)
    return dict(width=width,distractors=n,seed=seed,candidate_markers=len(pts),convex_groups=len(ranked),true_rank=idx,true_score=round(true_ratio[0],6),true_area_ratio=round(true_ratio[1],6),true_edge_ratio=round(true_ratio[2],6),hard_accept_true=true_ratio[1]<=2 and true_ratio[2]<=1.6,hard_accepted_groups=hard,true_warp_start=4*(idx-1)+1,exhaustive_warps=4*len(ranked))

def main():
    rows=[trial(w,n,s) for w,n,s in itertools.product(WIDTHS,DISTRACTORS,SEEDS)]
    assert len(rows)==48
    assert all(r['true_rank']>=1 and r['true_rank']<=r['convex_groups'] for r in rows)
    assert all(r['true_warp_start']<=r['exhaustive_warps'] for r in rows)
    with open('marker-rank-geometry48.jsonl','w',encoding='utf-8') as f:
        for r in rows:f.write(json.dumps(r,separators=(',',':'))+'\n')
    for n in DISTRACTORS:
        z=[r for r in rows if r['distractors']==n]
        print(json.dumps(dict(distractors=n,cases=len(z),rank1=sum(r['true_rank']==1 for r in z),max_rank=max(r['true_rank'] for r in z),median_rank=float(np.median([r['true_rank'] for r in z])),hard_accept=sum(r['hard_accept_true'] for r in z),max_exhaustive_warps=max(r['exhaustive_warps'] for r in z))))
    for w in WIDTHS:
        z=[r for r in rows if r['width']==w]
        print(json.dumps(dict(width=w,rank1=sum(r['true_rank']==1 for r in z),hard_accept=sum(r['hard_accept_true'] for r in z),max_rank=max(r['true_rank'] for r in z))))

if __name__=='__main__':main()
