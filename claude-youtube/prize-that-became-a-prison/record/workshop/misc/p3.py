import numpy as np
from PIL import Image
exec(open('proj.py').read().split("for nm,c")[0])
y=np.asarray(Image.open('/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/graded/leather_market/purchase.jpg').convert('L')).astype(float)
for lab,(x0,y0,x1,y1) in {'grid wall right':(1000,0,1280,230),'counter front of bag':(400,640,1000,700),'counter right of bag':(1060,440,1180,600),
   'org suit left':(180,100,330,400),'bg above bag':(620,60,880,200)}.items():
    print('%-22s mean %.0f'%(lab,y[y0:y1,x0:x1].mean()))
p,f=cam((-0.70,-1.75,1.54),(0.80,5.35,1.30),27)
for lab,X in [('carton A (1.9,1.2,0.4)',(1.9,1.2,0.4)),('carton B (2.3,0.6,0.4)',(2.3,0.6,0.4)),('shutter bar y1.2 z1.15',(1.31,1.2,1.15)),('shutter bar y-0.1 z1.15',(1.31,-0.1,1.15)),('floor inside (1.9,1.2,0)',(1.9,1.2,0))]:
    x,yy,z=p(X); print('%-26s x %.0f y %.0f'%(lab,x,yy))
