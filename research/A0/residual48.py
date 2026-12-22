from pathlib import Path
s=Path(__file__).with_name('cross_rank48.py').read_text()
s=s.replace('samples.append((z,q))','samples.append((z,q,np.repeat(d.min(1),5).reshape(-1,8).max(1)))')
s=s.replace('z,q=samples[0]; z2,q2=samples[1]','z,q,res=samples[0]; z2,q2,res2=samples[1]')
s=s.replace('score=(r,r+t,np.minimum(r,t),r-64*disagree,r-128*disagree,r+t-128*disagree)[method]','u=np.argsort(np.argsort(-res[b::75])); v=np.argsort(np.argsort(-res2[b::75])); score=(r,u,r+u,2*r+u,r+2*u,r+u+v)[method]')
exec(compile(s,'residual48','exec'))
