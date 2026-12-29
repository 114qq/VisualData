from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re, sys
import urllib.request
from urllib.parse import urlsplit
root = Path(sys.argv[1])
links = set()
for p in root.rglob('*.html'):
 html=p.read_text(encoding='utf-8')
 links.update(re.findall('href="(https://github.com/114qq/VisualData[^"]*)"',html))
 for run,artifact in re.findall('href="(https://github.com/114qq/VisualData/actions/runs/[0-9]+)" data-artifact="([0-9]+)"',html):
  links.add(run+'/artifacts/'+artifact)
def check(url):
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"VisualData-link-check/0.1"}), timeout=18) as response:
   print(response.status,url,urlsplit(response.url).path[:30],flush=True)
 except Exception as exc:
  print('ERROR',url,str(exc)[:80], flush=True)
with ThreadPoolExecutor(max_workers=3) as pool:
 list(pool.map(check,sorted(links)))
