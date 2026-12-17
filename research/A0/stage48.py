import hashlib,itertools,json,math

def staged(snapshots,budget):
 if type(budget) is not int or budget<0: raise ValueError('budget')
 tested=set(); valid=set(); previous=[set() for _ in range(75)]
 for level,groups in enumerate(snapshots):
  if len(groups)!=75 or any(type(x)!=bytes or len(x)!=223 for g in groups for x in g):raise ValueError('shape')
  groups=[list(dict.fromkeys(g)) for g in groups]
  if any(not p.issubset(g) for p,g in zip(previous,groups)):raise ValueError('nonmonotonic')
  previous=list(map(set,groups)); total=math.prod(map(len,groups))
  for combo in itertools.product(*groups):
   if combo in tested:continue
   if len(tested)>=budget:break
   tested.add(combo); f=b''.join(combo)
   if hashlib.sha256(f[:-32]).digest()==f[-32:]:valid.add(f[:-32])
   if len(valid)>1:return 'AMBIGUOUS',len(tested),len(valid)
  if level==2 and len(tested)==total:return ('VERIFIED' if valid else 'NO_VALID_PAYLOAD'),len(tested),len(valid)
 return 'SEARCH_INCOMPLETE',len(tested),len(valid)

if __name__=='__main__':
 for seed in (95800,95801):
  p=bytes([seed%256])*16693; q=p[:-1]+b'X'
  def chunks(p):
   f=p+hashlib.sha256(p).digest();return [[f[i:i+223]] for i in range(0,len(f),223)]
  a=chunks(p); b=chunks(q); w=bytes(223)
  for case in range(6):
   g=[x[:] for x in a]; h=[x[:] for x in a]; j=[x[:] for x in a]
   if case==1:g[-1]=[]
   if case==2:g[-1]=h[-1]=[w];j[-1]=[w,a[-1][0]]
   if case==3:j[-1]+=b[-1]
   if case==4:g[-1]=h[-1]=j[-1]=[w]
   if case==5:j[-1]+=[w,w]
   for budget in (0,1,2,4):
    result=staged([g,h,j],budget)
    total=2 if case in (2,3,5) else 1
    expected='SEARCH_INCOMPLETE' if budget<total else 'AMBIGUOUS' if case==3 else 'NO_VALID_PAYLOAD' if case==4 else 'VERIFIED'
    assert result[0]==expected,(case,budget,result)
    print(json.dumps([seed,case,budget,*result]))
