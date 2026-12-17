from pathlib import Path
s=Path(__file__).with_name('reopen48.py').read_text()
a='    print(json.dumps([mode,seed,noise,n,filled,calls,tested,int(ok)]),flush=True)'
b='''    truth=[f[i:i+223] for i in range(0,len(f),223)]
    covered=sum(v in p for v,p in zip(truth,pools)); product=1; rank=0
    for v,p in zip(truth,pools):
     product*=len(p)
     if v in p:rank=rank*len(p)+p.index(v)
    assert ok==(covered==75 and rank<64)
    print(json.dumps([mode,seed,noise,n,covered,filled,str(product),str(rank+1) if covered==75 else None,int(ok)]),flush=True)'''
assert a in s
exec(compile(s.replace(a,b),'coverage48','exec'))
