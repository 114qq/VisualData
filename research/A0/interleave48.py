from joint48 import enc, dec
import hashlib, json, random
J=75; N=223*J-32
for seed in range(4):
 p=random.Random(seed+94100).randbytes(N); f=p+hashlib.sha256(p).digest()
 blocks=[enc(f[i:i+223]) for i in range(0,len(f),223)]
 stream=bytes(x for row in zip(*blocks) for x in row)
 for count in (0,75,300,600,900,1125,1200,1201,1275,1500,1800,2400):
  c=bytearray(stream)
  for i in range(count):c[i]^=1+(i%255)
  out=[]; failed=0
  for k in range(J):
   try:out.append(dec(bytes(c[k::J]))[:223])
   except ValueError:failed+=1
  data=b''.join(out); valid=not failed and hashlib.sha256(data[:N]).digest()==data[N:]
  assert valid==(count<=1200)
  print(json.dumps(dict(seed=seed+94100,burst=count,failed=failed,valid=valid,exact=data==f)),flush=True)
