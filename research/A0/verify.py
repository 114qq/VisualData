import hashlib as h, json, math, struct, binascii, sys
from pathlib import Path

def mul(a,b):
    z=0
    while b:
        if b&1:z^=a
        a<<=1
        if a&256:a^=0x11d
        b>>=1
    return z

def slow(a,b):
    z=0
    for i in range(8):
        if b>>i&1:z^=a<<i
    for i in range(14,7,-1):
        if z>>i&1:z^=0x11d<<(i-8)
    return z

def power(a,n):
    z=1
    for _ in range(n):z=mul(z,a)
    return z

def poly(a,b):
    c=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):c[i+j]^=mul(x,y)
    return c

def gen(r):
    g=[1]
    for i in range(r):g=poly(g,[1,power(2,i)])
    return g

def rs(d,r=32):
    g=gen(r); w=list(d)+[0]*r
    for i in range(len(d)):
        a=w[i]
        for j,b in enumerate(g):w[i+j]^=mul(a,b)
    return d+bytes(w[-r:])

def syndrome(c,r=32):
    out=[]
    for i in range(r):
        z=0
        for b in c:z=slow(z,power(2,i))^b
        out.append(z)
    return out

def crc(d):
    z=65535
    for b in d:
        z^=b<<8
        for _ in range(8):z=((z<<1)^ (0x1021 if z&32768 else 0))&65535
    return z

def header(g,p,l):
    d=struct.pack('>HBBHBBI',0x5644,0,1,g,1,p,l)
    return d+struct.pack('>H',crc(d))

def bits(d):return [b>>i&1 for b in d for i in range(7,-1,-1)]
def unbits(b):return bytes(sum(b[i+j]<<(7-j) for j in range(8)) for i in range(0,len(b),8))
def layout(g):
    m=[[1]*g for _ in range(g)]; reserved=set()
    for y,x in [(0,0),(0,g-7),(g-7,0),(g-7,g-7)]:
        for i in range(max(0,y-1),min(g,y+8)):
            for j in range(max(0,x-1),min(g,x+8)):reserved.add((i,j))
        for i in range(7):
            for j in range(7):m[y+i][x+j]=int(not(i in (0,6) or j in (0,6) or (2<=i<=4 and 2<=j<=4)))
        if y and x:m[y+3][x+3]=1
    for i in range(8,g-8):
        for y,x in [(7,i),(i,7),(g-8,i)]:m[y][x]=(i-8)%2;reserved.add((y,x))
    data=[(y,x) for y in range(8,g-8) for x in range(8,g-8)]
    slots=[(y,x) for y in range(g) for x in range(g) if (y,x) not in reserved and (y<8 or y>=g-8 or x<8 or x>=g-8)]
    return m,slots,data

def params(g,p):
    if g not in (64,96,128,192) or p not in (1,3):raise ValueError('unsupported')
    j=(g-16)**2//2040;s=255*j;a=1 if p==1 else math.isqrt(s-1)+1
    while math.gcd(a,s)!=1:a+=1
    return j,s,a

def encode(g,p,d):
    j,s,a=params(g,p)
    if len(d)>223*j-32:raise ValueError('length')
    hd=header(g,p,len(d)); f=(d+h.sha256(d).digest()).ljust(j*223,b'\0'); blocks=[rs(f[i:i+223]) for i in range(0,len(f),223)]
    stream=bytes(b[k] for k in range(255) for b in blocks); placed=bytearray(s)
    for t,b in enumerate(stream):placed[a*t%s]=b
    m,slots,data=layout(g)
    for (y,x),b in zip(slots,bits(hd)*3):m[y][x]=b
    for (y,x),b in zip(data,bits(placed)):m[y][x]=b
    rows=['1'*(g+8)]*4+['1111'+''.join(map(str,row))+'1111' for row in m]+['1'*(g+8)]*4
    return dict(g=g,profile=p,payload=d.hex(),header=hd.hex(),frame=f.hex(),codewords=[b.hex() for b in blocks],interleaved=stream.hex(),placed=placed.hex(),a=a,header_slots=len(slots),matrix=rows,matrix_sha256=h.sha256(('\n'.join(rows)+'\n').encode()).hexdigest())

def decode(rows):
    g=len(rows)-8
    if g not in (64,96,128,192) or any(len(r)!=g+8 or set(r)-set('01') for r in rows):raise ValueError('matrix')
    m,slots,data=layout(g); get=lambda y,x:int(rows[y+4][x+4]); raw=[get(y,x) for y,x in slots[:336]]
    hd=unbits([int(sum(raw[i+k*112] for k in range(3))>=2) for i in range(112)])
    magic,rev,method,gg,b,p,l,c=struct.unpack('>HBBHBBIH',hd)
    if (magic,rev,method,gg,b)!=(0x5644,0,1,g,1) or crc(hd[:12])!=c:raise ValueError('header')
    j,s,a=params(g,p)
    if l>223*j-32:raise ValueError('length')
    placed=unbits([get(y,x) for y,x in data[:s*8]]); stream=bytes(placed[a*t%s] for t in range(s)); blocks=[stream[i::j] for i in range(j)]
    if any(any(syndrome(b)) for b in blocks):raise ValueError('syndrome (no correction)')
    f=b''.join(b[:223] for b in blocks)
    if f[l:l+32]!=h.sha256(f[:l]).digest() or any(f[l+32:]):raise ValueError('integrity')
    return f[:l]

def main():
    assert all(mul(a,b)==slow(a,b) for a in range(256) for b in range(256))
    assert len({power(2,i) for i in range(255)})==255 and power(2,255)==1
    assert all(mul(a,power(a,254))==1 for a in range(1,256))
    assert crc(b'123456789')==binascii.crc_hqx(b'123456789',65535)==0x29b1
    vectors=[]; checks=[]
    for g in (64,96,128,192):
        for p in (1,3):
            j,s,a=params(g,p);assert len({a*t%s for t in range(s)})==s
            for d in (b'',b'VisualData',bytes(i%256 for i in range(j*223-32))):
                v=encode(g,p,d);assert decode(v['matrix'])==d;assert bytes.fromhex(v['header'])[-2:]==binascii.crc_hqx(bytes.fromhex(v['header'])[:12],65535).to_bytes(2,'big');checks.append([g,p,len(d),'PASS'])
                if (g,p,len(d)) in [(64,1,0),(64,1,10),(96,3,10)]:vectors.append(v)
    v=vectors[1];g=v['g'];_,slots,data=layout(g)
    def flip(rows,coords):
        m=[list(r) for r in rows]
        for y,x in coords:m[y+4][x+4]=str(1-int(m[y+4][x+4]))
        return [''.join(r) for r in m]
    assert decode(flip(v['matrix'],[slots[0]]))==b'VisualData'
    negative=[]
    for name,rows in [('header_crc',flip(v['matrix'],[slots[0],slots[112]])),('payload_syndrome',flip(v['matrix'],[data[0]])),('bad_shape',v['matrix'][:-1])]:
        try:decode(rows);raise AssertionError(name)
        except ValueError as e:negative.append([name,str(e)])
    for g,p,d in [(65,1,b''),(64,4,b''),(64,1,bytes(192))]:
        try:encode(g,p,d);raise AssertionError('accepted')
        except ValueError as e:negative.append([f'encode_{g}_{p}_{len(d)}',str(e)])
    result=dict(runtime=sys.version.split()[0],gf_products=65536,gf_inverses=255,crc='29b1',generator32=bytes(gen(32)).hex(),gf_example=mul(0x53,0xca),roundtrips=checks,negative=negative,header_single_flip='PASS',vectors=vectors)
    Path(__file__).with_name('generated-A01.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='vectors'}));print([(v['g'],v['profile'],v['header'],v['matrix_sha256'],v['header_slots']) for v in vectors])
if __name__=='__main__':main()
