from pathlib import Path
from rs_actual import dec
s=Path(__file__).with_name('robust48.py').read_text()
s=s.replace('94001','94003').replace("('clean','blur','noise','offset','blur_noise','combined')","('offset','combined')")
s=s.replace("for name,interp in [('nearest',cv.INTER_NEAREST),('linear',cv.INTER_LINEAR)]:", "for name,delta,sharp in [('baseline',0,0),('oracle',-0.5,0),('oracle_sharp',-0.5,1),('palette',0,0),('palette_sharp',0,1),('sharp',0,1)]:\n     work=img if not sharp else cv.addWeighted(img,2,cv.GaussianBlur(img,(0,0),0.7),-1,0)\n     if name.startswith('palette'):\n      def cost(d):\n       q=cv.remap(work,(xy[::8,0]+d).reshape(-1,1),(xy[::8,1]+d).reshape(-1,1),cv.INTER_NEAREST).reshape(-1,3).astype(float)\n       return ((q[:,None]-pal)**2).sum(2).min(1).mean()\n      delta=min((-0.75,-0.5,-0.25,0,0.25),key=cost)\n     interp=cv.INTER_NEAREST")
s=s.replace('cv.remap(img,xy[:,0].reshape(-1,1),xy[:,1].reshape(-1,1),interp)','cv.remap(work,(xy[:,0]+delta).reshape(-1,1),(xy[:,1]+delta).reshape(-1,1),interp)').replace('scheme=name,errors=', 'scheme=name,delta=delta,errors=')
exec(compile(s,'refine48','exec'))
