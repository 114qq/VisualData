import hashlib, struct, binascii, json
from pathlib import Path
from rs_actual import dec
ns={}; exec(Path(__file__).with_name('test_payload_clean.py').read_text().split('RGB=np.array')[0],ns); enc=ns['enc']
def candidate(p,damage):
 h=struct.pack('>HBBHBBI',0x5644,0,32,192,5,1,len(p)); h+=struct.pack('>H',binascii.crc_hqx(h,65535))
 f=(p+hashlib.sha256(p).digest()).ljust(223,b'\0')
 if damage=='sha': f=bytes([f[0]^1])+f[1:]
 c=bytearray(enc(f))
 if damage=='crc': h=h[:-1]+bytes([h[-1]^1])
 for i in range({'rs16':16,'rs17':17}.get(damage,0)): c[i]^=i+1
 return h,bytes(c)
def validate(h,c):
 if len(h)!=14 or len(c)!=255 or binascii.crc_hqx(h[:12],65535)!=int.from_bytes(h[12:],'big'): return None
 magic,ver,mode,g,bpp,pal,n=struct.unpack('>HBBHBBI',h[:12])
 if (magic,ver,mode,g,bpp,pal)!=(0x5644,0,32,192,5,1) or n>191:return None
 try:f=dec(c)[:223]
 except ValueError:return None
 p=f[:n]
 return p if hashlib.sha256(p).digest()==f[n:n+32] and not any(f[n+32:]) else None
def search(cs,budget):
 if type(budget) is not int or budget<0:raise ValueError('budget')
 found={p for h,c in cs[:budget] if (p:=validate(h,c)) is not None}
 return 'AMBIGUOUS' if len(found)>1 else 'SEARCH_INCOMPLETE' if budget<len(cs) else 'VERIFIED' if found else 'NO_VALID_PAYLOAD'
if __name__=='__main__':
 a=candidate(b'alpha','clean'); b=candidate(b'bravo','rs16'); bad=candidate(b'alpha','rs17')
 cases=[('clean',[a],1),('rs16',[b],1),('rs17',[bad],0),('crc',[candidate(b'alpha','crc')],0),('sha',[candidate(b'alpha','sha')],0),('duplicate',[a,candidate(b'alpha','rs16')],1),('conflict',[a,b],2),('late_conflict',[a,bad,b],2),('invalid_first',[bad,a],1),('empty',[candidate(b'','clean')],1),('none',[],0),('bad_last',[a,b,bad],2)]
 for name,cs,n in cases:
  for budget in range(4):
   expected='AMBIGUOUS' if n==2 and budget>=(3 if name=='late_conflict' else 2) else 'SEARCH_INCOMPLETE' if budget<len(cs) else 'VERIFIED' if n else 'NO_VALID_PAYLOAD'
   actual=search(cs,budget); assert actual==expected,(name,budget,actual,expected)
   print(json.dumps(dict(case=name,budget=budget,status=actual)))
 for invalid in (-1,True,1.5,None):
  try:search([],invalid)
  except ValueError:continue
  raise AssertionError(invalid)
