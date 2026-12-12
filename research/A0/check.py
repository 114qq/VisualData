import sys,random,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import verify as old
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
def pm(a,b):
 c=[0]*(len(a)+len(b)-1)
 for i,x in enumerate(a):
  for j,y in enumerate(b):c[i+j]^=m(x,y)
 return c
def syn(c,r):return [ev(c[::-1],E[i]) for i in range(r)]
def enc(d,r):
 g=[1]
 for i in range(r):g=pm(g,[E[i],1])
 w=list(d)+[0]*r
 for i in range(len(d)):
  z=w[i]
  for j in range(r+1):w[i+j]^=m(z,g[r-j])
 return d+bytes(w[-r:])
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
def dec(c,r,eras=()):
 n=len(c); eras=list(eras)
 if n!=255 or len(set(eras))!=len(eras) or any(i<0 or i>=n for i in eras) or len(eras)>r:raise ValueError('erasures')
 s=syn(c,r); f=s[:]; loc=[1]
 for i in eras:
  x=E[n-1-i];loc=pm(loc,[1,x]);f=[f[j+1]^m(x,f[j]) for j in range(len(f)-1)]
 u=bm(f)
 if 2*(len(u)-1)+len(eras)>r:raise ValueError('radius')
 loc=pm(loc,u); pos=[i for i in range(n) if ev(loc,inv(E[n-1-i]))==0]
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
def main():
 rng=random.Random(20261212); counts={}; beyond={}
 for r in (16,32,64):
  count=0
  for v in range(r+1):
   for e in {0,(r-v)//2}:
    d=rng.randbytes(255-r); c=enc(d,r); assert c==old.rs(d,r)
    p=rng.sample(range(255),e+v); w=bytearray(c)
    for i in p:w[i]^=rng.randrange(1,256)
    assert dec(w,r,p[:v])==c;count+=1
  counts[r]=count
  d=rng.randbytes(255-r);c=enc(d,r);w=bytearray(c)
  for i in range(r//2+1):w[i]^=1
  try: z=dec(w,r);beyond[r]='exact' if z==c else 'miscorrection'
  except ValueError:beyond[r]='rejected'
 raw=json.loads((Path(old.__file__).parent/'full-vectors.json').read_text())
 for v in raw['vectors']:
  f=bytes.fromhex(v['frame']);assert [enc(f[i:i+223],32).hex() for i in range(0,len(f),223)]==v['codewords'];assert old.encode(v['g'],v['profile'],bytes.fromhex(v['payload']))==v
 v=raw['vectors'][1]; _,_,cells=old.layout(64)
 for offset in (10,42):
  f=bytearray.fromhex(v['frame']);f[offset]^=1;c=enc(f,32);rows=[list(x) for x in v['matrix']]
  for (y,x),b in zip(cells,old.bits(c)):rows[y+4][x+4]=str(b)
  try:old.decode([''.join(x) for x in rows]);raise AssertionError('integrity accepted')
  except ValueError as e:assert str(e)=='integrity'
 import qrcode,cv2,numpy as np
 qr=[]
 for d in ('VisualData','A'*128,'0123456789'*30):
  q=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_L,box_size=8,border=4);q.add_data(d);q.make(fit=True);im=np.array(q.make_image().convert('L'));out,_,_=cv2.QRCodeDetector().detectAndDecode(im);qr.append({'length':len(d),'version':q.version,'exact':out==d})
 result=dict(runtime=sys.version.split()[0],seed=20261212,within=counts,beyond=beyond,fixture_rs=3,integrity_rejections=2,qr=qr,opencv=cv2.__version__);print(json.dumps(result));Path(__file__).with_name('results-A02.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
