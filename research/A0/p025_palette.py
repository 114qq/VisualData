import numpy as np, cv2, json
from pathlib import Path
from itertools import product

def features(x,space):
    x=np.asarray(x,dtype=np.float32)
    return x.reshape(-1,3) if space=='RGB' else cv2.cvtColor((x/255).reshape(-1,1,3),cv2.COLOR_RGB2Lab).reshape(-1,3)
def distance(p,space):
    f=features(p,space); d=np.linalg.norm(f[:,None]-f[None,:],axis=2); np.fill_diagonal(d,np.inf); return float(d.min())
def search(space):
    c=np.array(list(product(range(32,225,24),repeat=3)),dtype=np.float32); f=features(c,space); best=None; score=-1
    for start in np.random.default_rng(51).choice(len(c),32,replace=False):
        ids=[start]; d=np.linalg.norm(f-f[start],axis=1)
        for _ in range(15):
            i=int(d.argmax());ids.append(i);d=np.minimum(d,np.linalg.norm(f-f[i],axis=1))
        p=c[ids]; s=distance(p,space)
        if s>score:best=p;score=s
    return best

def main():
    palettes={'baseline':np.array(list(product((32,224),(32,96,160,224),(32,224))),dtype=np.float32),'RGB':search('RGB'),'Lab':search('Lab')}; rows=[]
    for name,p in palettes.items():
        for seed in (26001,26002,26003):
            rng=np.random.default_rng(seed); labels=rng.integers(0,16,(80,80)); im=np.repeat(np.repeat(p[labels],8,0),8,1)
            for sigma in (0,2,3,4):
                x=cv2.GaussianBlur(im,(0,0),sigma) if sigma else im.copy();x=np.clip(x+rng.normal(0,8,x.shape),0,255).astype(np.float32); v=x.reshape(80,8,80,8,3).transpose(0,2,1,3,4)[:,:,3:5,3:5].mean((2,3))
                for space in ('RGB','Lab'):
                    a=features(v,space); b=features(p,space); pred=((a[:,None]-b)**2).sum(2).argmin(1);rows.append(dict(palette=name,seed=seed,sigma=sigma,metric=space,errors=int((pred!=labels.ravel()).sum()),symbols=6400))
    result={'palettes':{n:{'colors':p.astype(int).tolist(),'min_rgb':distance(p,'RGB'),'min_lab':distance(p,'Lab')} for n,p in palettes.items()},'trials':rows};Path(__file__).with_name('results.json').write_text(json.dumps(result,indent=2));print(json.dumps(result['palettes']));
    for n in palettes:
        for s in ('RGB','Lab'):
            print(n,s,[sum(r['errors'] for r in rows if r['palette']==n and r['metric']==s and r['sigma']==k) for k in (0,2,3,4)])
if __name__=='__main__':main()
