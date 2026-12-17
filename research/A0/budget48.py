from pathlib import Path
import json
# Replay recorded outcomes, not a new image experiment.
for filename in ('multistart48.jsonl','heldout48.jsonl'):
 rows=[json.loads(x) for x in Path(__file__).with_name(filename).read_text().splitlines()]
 for i in range(0,len(rows),3):
  a,b,c=rows[i:i+3]
  assert [r['scheme'] for r in (a,b,c)]==['baseline','single','multi']
  for limit in (0,65,330):
   stages=[(0,a),(65,b),(330,c)]
   tried=[(cost,r) for cost,r in stages if cost<=limit]
   found=next(((cost,r) for cost,r in tried if r['exact']),None)
   print(json.dumps(dict(dataset=filename,mode=a['mode'],width=a['width'],amp=a['amp'],budget=limit,recovered=found is not None,cost=found[0] if found else tried[-1][0],status='SEARCH_INCOMPLETE' if limit<330 or (found and found[0]<330) else 'UNVERIFIED_SCOPE')))
