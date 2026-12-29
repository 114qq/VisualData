"""Prove the source stack by replaying tree deltas in a throwaway index. No ref updates."""
import json,os,re,subprocess,sys,tempfile
from pathlib import Path
from hashlib import sha256
MAIN="71940589dad9eb58b82ce35c24534aff9ed3f761"
KIT="8ff15eede0af9cb5aace3f7a9adc0fcc0b246f28"
MAP="applications/VisualData-0.1.2-png-share/INTEGRATION-MAP.md"
def run(*args, data=None, env=None):
    return subprocess.run(["git","-c","core.autocrlf=false",*args],input=data,stdout=subprocess.PIPE,check=True,env=env).stdout
def git(*args,**kw):
    return run(*args,**kw).decode().strip()
def tree(ref):
    return git("rev-parse",ref+"^{tree}")
def require(ok,msg):
    if not ok: raise RuntimeError(msg)
table=git("show",KIT+":"+MAP)
prs={int(n):(base,head) for n,base,head in re.findall(r"^\| #(\d+) \| .*? @ "+chr(96)+r"([0-9a-f]{40})"+chr(96)+r" \| .*? @ "+chr(96)+r"([0-9a-f]{40})",table,re.M)}
require(list(prs)==[20,28,32,37,38,40,41,42,43,44,46,47,48,50,52,55,59,61,62,64,66,73],str(prs))
split20=prs[28][0]
split40=prs[41][0]
common=git("merge-base",MAIN,split20)
require(tree(MAIN)==tree(common) and common==prs[20][0],"main tree drift")
require(git("merge-base",prs[20][1],split20)==split20,"#20 fork")
require(git("merge-base",prs[40][1],prs[41][1])==split40,"#40 fork")
def changed(a,b):
    return git("diff","--name-status","--no-renames",a,b).splitlines()
def side(a,b):
    return dict(base=a,source=b,merge_base=git("merge-base",a,b),tree=tree(b),commits=int(git("rev-list","--count",a+".."+b)),files=changed(a,b))
tails={"20":side(split20,prs[20][1]),"40":side(split40,prs[40][1])}
require(tails['20']['commits']==61 and len(tails['20']['files'])==15 and {x.split("\t")[1] for x in tails['20']['files'] if not x.endswith(".md")}=={"prototypes/VDCode-MaxVerify-clickable-model-v0.1.html","prototypes/VDCode-Prompt-clickable-model-v0.1.html"},str(tails['20']))
require(tails['40']['commits']==5 and len(tails['40']['files'])==2,"#40 tail")
stages=[]
with tempfile.TemporaryDirectory() as folder:
    env=dict(os.environ,GIT_INDEX_FILE=str(Path(folder)/"scratch.index"))
    git("read-tree",MAIN,env=env)
    prev=MAIN
    for label,src in [("20-base",split20)]+[(("40-base",split40) if i==40 else (str(i),p[1])) for i,p in prs.items() if i!=20]+[("87",KIT)]:
        base=git("merge-base",prev,src)
        require(tree(base)==tree(prev),f"divergence before {label}: {base} vs {prev}")
        patch=run("diff","--no-renames","--binary","--full-index",prev,src)
        if patch: run("apply","--cached","--whitespace=nowarn","-",data=patch,env=env)
        rebuilt=git("write-tree",env=env)
        require(tree(src)==rebuilt,"replay tree mismatch: "+label)
        files=changed(prev,src)
        print(label,src[:10],base[:10],rebuilt[:10],len(files),flush=True)
        stages.append(dict(stage=label,previous=prev,source=src,merge_base=base,tree=rebuilt,files=files,patch_sha256=sha256(patch).hexdigest(),conflicts=[],check="cached patch applied, reconstructed tree equals source"))
        prev=src
Path(sys.argv[1]).write_text(json.dumps(dict(main=MAIN,main_tree=tree(MAIN),omitted_tails=tails,steps=stages),indent=2)+"\n",encoding="utf-8")
