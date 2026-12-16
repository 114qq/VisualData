import unified as u, c32 as c, verify as V, numpy as np, json
rows=[]
def test(name,im,raw):
 try:out=u.decode(im); ok=out==raw and raw is not None
 except ValueError:ok=raw is None
 rows.append(dict(case=name,pass_=ok)); assert ok,name
for p in (1,3):
 for raw in (b'',b'VisualData'):
  m=V.encode(64,p,raw)['matrix']; im=np.repeat(np.repeat(np.array([list(map(int,r)) for r in m],np.uint8)*255,8,0),8,1); im=np.repeat(im[:,:,None],3,2);test(f'binary-{p}-{len(raw)}',np.rot90(im),raw)
for name,pal in [('rgb',u.RGB),('ycc',u.YCC)]:
 c.P=pal
 for raw in (b'',b'VisualData',bytes(range(256))*12):
  im=c.encode(96,raw);test(f'{name}-{len(raw)}',np.rot90(im,2),raw)
  if raw==b'VisualData':
   bad=im.copy();_,slots,_=V.layout(96)
   for y,x in slots[:336]:bad[(y+4)*8:(y+5)*8,(x+4)*8:(x+5)*8]=255
   test(name+'-bad-header',bad,None)
test('blank',np.full((832,832,3),255,np.uint8),None)
print(json.dumps(rows))
