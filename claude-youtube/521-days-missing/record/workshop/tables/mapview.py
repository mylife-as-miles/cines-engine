import sys,time; sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages'); sys.dont_write_bytecode=True
import numpy as np, map_table_print as mp
from PIL import Image
t=time.time(); A,B=mp.fields(1.2,.8,{"utah":(.144,-.096),"oregon":(-.384,.08)}, nx=int(sys.argv[1])); print('t',time.time()-t)
el,hs,rv,lk=[A[...,i] for i in range(4)]; print('el pct',np.percentile(el,[1,10,25,50,75,90,99]).round(2),'steep',np.percentile(B[...,1],[10,50,90,99]).round(4))
R=mp.RAMP
c=np.stack([np.interp(el,[p for p,_ in R],[q[k] for _,q in R]) for k in range(3)],-1)
wd=np.kron(B[...,2],np.ones((2,2)))[:el.shape[0],:el.shape[1]]
c=c*(1-(wd*.0)[...,None])
sh=np.interp(hs,[0,.5,1],[.30,1,1.5]); c=c*sh[...,None]
riv=np.clip(1-rv/.12,0,1)[...,None]; c=c*(1-riv)+np.array([.04,.24,.66])*riv
lw=np.clip(-lk/.15,0,1)[...,None]; deep=np.interp(-lk,[0,2.5,9],[0,.6,1])[...,None]; lc=np.array([.16,.50,.86])*(1-deep)+np.array([.03,.20,.62])*deep
c=c*(1-lw)+lc*lw
s=np.where(c<=.0031308,12.92*c,1.055*np.clip(c,1e-6,None)**(1/2.4)-.055)
Image.fromarray((np.clip(s,0,1)*255).astype('uint8')[::-1]).save('$WORK/tables/map.png')
