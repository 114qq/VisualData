# RS decoder adapted from repository check.py (main 1d42c562).
E=[1]; L=[0]*256
for i in range(254):
 x=E[-1]*2; E.append(x^285 if x>=256 else x)
for i,x in enumerate(E):L[x]=i
E*=2
def m(a,b):return E[L[a]+L[b]] if a and b else 0
def inv(a):
 if not a:raise ValueError('zero inverse')
 return E[255-L[a]]
def ev(p,x):
 y=0
 for a in reversed(p):y=m(y,x)^a
 return y
def syn(c,r):return [ev(c[::-1],E[i]) for i in range(r)]
def bm(s):
 C=[1]; B=[1]; l=0; shift=1; b=1
 for n in range(len(s)):
  d=s[n]
  for i in range(1,l+1):d^=m(C[i],s[n-i])
  if not d:shift+=1;continue
  T=C[:]; f=m(d,inv(b)); C += [0]*max(0,len(B)+shift-len(C))
  for i,x in enumerate(B):C[i+shift]^=m(f,x)
  if 2*l<=n:l=n+1-l;B=T;b=d;shift=1
  else:shift+=1
 return C[:l+1]
def dec(c,r=32):
 n=len(c); s=syn(c,r); loc=bm(s)
 if 2*(len(loc)-1)>r:raise ValueError('radius')
 pos=[i for i in range(n) if ev(loc,inv(E[n-1-i]))==0]
 if len(pos)!=len(loc)-1:raise ValueError('roots')
 k=len(pos); A=[[E[((n-1-i)*j)%255] for i in pos]+[s[j]] for j in range(k)]
 for j in range(k):
  p=next((i for i in range(j,k) if A[i][j]),None)
  if p is None:raise ValueError('singular')
  A[j],A[p]=A[p],A[j]; z=inv(A[j][j]);A[j]=[m(x,z) for x in A[j]]
  for i in range(k):
   if i!=j:
    z=A[i][j];A[i]=[x^m(z,y) for x,y in zip(A[i],A[j])]
 out=bytearray(c)
 for i,row in zip(pos,A):out[i]^=row[-1]
 if any(syn(out,r)):raise ValueError('syndrome')
 return bytes(out)
if __name__=='__main__':
 from pathlib import Path
 import json
 s=Path(__file__).with_name('test_payload_clean.py').read_text()
 s=s[:s.index('   out=np.packbits(bb)')]+'''   out=np.packbits(bb).tobytes(); failed=[]; corrected=[]
   for i in range(j):
    try: corrected.append(dec(out[i::j])[:223])
    except ValueError: failed.append(i)
   f=b''.join(corrected); print(json.dumps(dict(mode=mode,g=g,width=width,failed=failed,exact=not failed and f==frame)))
'''
 exec(compile(s,'test_payload_clean.py','exec'))
