import threading,sys,time
from pathlib import Path
sys.path.insert(0,'web')
from serve import server
from playwright.sync_api import sync_playwright
old,new,output = map(Path,sys.argv[1:])
def start(folder, port=0):
    http=server(folder,port)
    threading.Thread(target=http.serve_forever,daemon=True).start()
    return http
def close(http):
    http.shutdown()
    http.server_close()
def ready(p):
    p.wait_for_selector("body[data-ready=true]",timeout=45000)
def watch(p):
    print('Page',p.title(),p.locator('#offline').inner_text(),flush=True)
with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader']) as browser:
 print('Chrome',browser.version,flush=True)
 with browser.new_context(locale='en') as ctx:
  first=start(old)
  url=f'http://127.0.0.1:{first.server_port}/'
  try:
   page=ctx.new_page()
   page.goto(url)
   ready(page)
   watch(page)
   assert page.title()=='VisualData'
   page.fill('#text','synthetic pending data')
   previous=page.evaluate('() => caches.keys()')
   assert len(previous)==1
  finally:close(first)
  second=start(new,first.server_port)
  try:
   page.evaluate("async () => { const r=await navigator.serviceWorker.ready; await r.update(); }")
   page.wait_for_function('async () => !!(await navigator.serviceWorker.ready).waiting',timeout=30000)
   assert page.input_value('#text')=='synthetic pending data' and page.title()=='VisualData'
   print("PASS old tab keeps synthetic text while new worker waits",flush=True)
   page.close()
   time.sleep(.8)
   p=ctx.new_page()
   p.goto(url)
   ready(p);watch(p)
   assert 'VDCode' in p.title() and p.locator('#offline.ready').count()==1
   keys=p.evaluate("()=>caches.keys()")
   assert len(keys)==1 and keys!=previous
   print("PASS new cache active and old scoped cache removed",flush=True)
   ctx.set_offline(True)
   p.reload()
   ready(p);watch(p)
   assert p.locator('#offline.ready').count()==1
   print("PASS offline after upgrade",flush=True)
  finally:close(second)
 with browser.new_context(locale='en') as ctx:
  s=start(new)
  try:
   url=f'http://127.0.0.1:{s.server_port}/'
   p=ctx.new_page()
   ctx.set_offline(True)
   failed=False
   try:p.goto(url,timeout=6500)
   except Exception as exc:
    failed=True; print('Expected cold offline failure',str(exc).splitlines()[0],flush=True)
   assert failed
   ctx.set_offline(False)
   p.goto(url)
   ready(p);watch(p)
   assert p.locator('#offline.ready').count()==1
   p.evaluate("""async()=>{const [name]=await caches.keys();await caches.delete(name)}""")
   p.reload()
   ready(p);watch(p)
   assert p.locator('#offline.ready').count()==0
   p.screenshot(path=output/'after-eviction.png')
   print("PASS no false offline marker after cache removal")
  finally:close(s)
