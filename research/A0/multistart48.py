from pathlib import Path
s=Path(__file__).with_name('corner48.py').read_text()
s=s.replace('94005','94006').replace('(0,.25,.5,.75)','(.5,1.,1.5,2.)').replace('95000+case','96000+case+width*10+(100000 if mode=="YCC" else 0)')
a=s.index('    best=noisy.copy()'); b=s.index('     vv=sample(c)',a)
s=s[:a]+'''    def refine(start):
     best=start.copy(); score=cost(best)
     for step in (1.,.5,.25,.125):
      for k in range(8):
       for sign in (-1,1):
        c=best.copy(); c.flat[k]+=sign*step; trial=cost(c)
        if trial<score:best,score=c,trial
     return best
    single=refine(noisy)
    rng=np.random.default_rng(97000+case+width*10+(100000 if mode=='YCC' else 0))
    starts=[single]+[refine(noisy+rng.uniform(-1,1,(4,2)).astype(np.float32)) for _ in range(4)]
    best=min(starts,key=cost)
    for name,c in [('baseline',noisy),('single',single),('multi',best)]:
'''+s[b:]
exec(compile(s,'multistart48','exec'))
