from channelbank import c, np, cv2, random, hashlib, json, product, decode

def run():
 for q,sub,(y,x) in product((12,25),(420,444),((3,10),(12,5))):
  g=192; j=75; raw=random.Random(84193).randbytes(j*223-32); im=c.encode(g,raw); n=len(im)
  z=cv2.copyMakeBorder(im,y,8,x,8,cv2.BORDER_CONSTANT,value=(255,255,255)); ok,b=cv2.imencode('.jpg',z[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,q,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_420 if sub==420 else cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); assert ok
  z=cv2.imdecode(b,1)[y:y+n,x:x+n,::-1]; a=z.reshape(n//8,8,n//8,8,3).transpose(0,2,1,3,4); _,_,cells=c.V.layout(g); coords=np.array(cells[:408*j])+4; a=a[coords[:,0],coords[:,1]]
  results=[]
  for w in (4,2,6,8):
   k=(8-w)//2; v=a[:,k:k+w,k:k+w].mean((1,2)); out=decode(((v[:,None]-c.P)**2).sum(2).argmin(1)); results.append('exact' if out==raw else 'reject' if out is None else 'wrong')
  print(json.dumps(dict(q=q,sub=sub,y=y,x=x,windows=results)),flush=True)
if __name__=='__main__':run()
