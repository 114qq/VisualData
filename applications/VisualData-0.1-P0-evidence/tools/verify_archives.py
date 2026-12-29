"""Check full Actions downloads against recorded artifact and package digests."""
from pathlib import Path
from hashlib import sha256
import json,sys
b=Path(sys.argv[1])
i=b/'incoming'
p=json.loads((i/'exchange-report/manifest.json').read_bytes())
sha=p['source_commit']
assert sha==sys.argv[2]
meta=json.loads((b/'product-jobs.json').read_bytes())
run=next(r for r in meta if r['id']==52322463901)
assert run['source']==sha and run['conclusion']=='success'
def digest(f):
    h=sha256()
    with f.open('rb') as s:
        for block in iter(lambda:s.read(1024*1024),b''):h.update(block)
    return h.hexdigest()
for row in run["artifacts"]:
    name=row["name"]
    root=b/"owners" if name.startswith("VisualData-P0-") else i
    z=root/(name+".zip")
    assert z.stat().st_size == row["size_in_bytes"] and 'sha256:'+digest(z)==row['digest'],name
    print("Verified artifact",row['id'],name,row['digest'])
for platform,x in p['packages'].items():
    name=f"VisualData-P0-{platform}-{sha}"
    folder=b/'owners'/name
    assert (folder/'SOURCE_COMMIT.txt').read_text().strip()==sha
    base=x['archive'].replace("0.1-",f"0.1-{sha[:12]}-")
    expected=x['package_sha256']
    assert (folder/"SHA256SUMS").read_text().split()==[expected,base]
    assert digest(folder/base)==expected==digest(i/x['artifact']/x['archive'])
    print("Verified identical archive",base,expected)
