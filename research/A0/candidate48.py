import hashlib, hmac, json

def frame(p):
    return (p+hashlib.sha256(p).digest()).ljust(223,b'\0')

def validate(f,n):
    if not isinstance(n,int) or n<0 or n+32>len(f): return None
    p=f[:n]
    if not hmac.compare_digest(f[n:n+32],hashlib.sha256(p).digest()) or any(f[n+32:]): return None
    return p

def search(candidates,budget):
    found=set()
    for f,n in candidates[:budget]:
        p=validate(f,n)
        if p is not None: found.add(p)
    if len(found)>1: return 'AMBIGUOUS'
    if budget<len(candidates): return 'SEARCH_INCOMPLETE'
    return 'VERIFIED' if found else 'NO_VALID_PAYLOAD'

a,b=b'alpha',b'bravo'; A,B=frame(a),frame(b)
D=bytes([A[0]^1])+A[1:]; P=A[:-1]+b'\1'
cases=[('unique',[(A,5)],'VERIFIED'),('duplicate',[(A,5),(A,5)],'VERIFIED'),('conflict',[(A,5),(B,5)],'AMBIGUOUS'),('late_conflict',[(A,5),(D,5),(B,5)],'AMBIGUOUS'),('bad_sha',[(D,5)],'NO_VALID_PAYLOAD'),('bad_padding',[(P,5)],'NO_VALID_PAYLOAD'),('bad_length',[(A,999)],'NO_VALID_PAYLOAD'),('empty_payload',[(frame(b''),0)],'VERIFIED'),('invalid_then_valid',[(D,5),(A,5)],'VERIFIED'),('valid_then_invalid',[(A,5),(D,5)],'VERIFIED'),('no_candidates',[],'NO_VALID_PAYLOAD'),('conflict_then_invalid',[(A,5),(B,5),(D,5)],'AMBIGUOUS')]
for name,cs,full in cases:
    for budget in (0,1,2,3):
        expected=full if budget>=len(cs) else 'SEARCH_INCOMPLETE'
        if name=='conflict_then_invalid' and budget==2: expected='AMBIGUOUS'
        actual=search(cs,budget)
        assert actual==expected,(name,budget,actual,expected)
        print(json.dumps(dict(case=name,budget=budget,status=actual)))
