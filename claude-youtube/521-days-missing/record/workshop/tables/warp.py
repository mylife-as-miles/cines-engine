import json,numpy as np
from PIL import Image
D='$WORK/tables/'
H=np.array(json.load(open(D+'H.json'))); im=np.asarray(Image.open(D+'map.png'))
yy,xx=np.mgrid[0:540,0:960]; q=np.linalg.inv(H)@np.stack([xx.ravel(),yy.ravel(),np.ones(xx.size)])
u,v=q[0]/q[2],q[1]/q[2]; w=(H[2,0]*u+H[2,1]*v+H[2,2]).reshape(540,960)
ok=((u>0)&(u<1)&(v>0)&(v<1)).reshape(540,960)&(w>0)
px=im[np.clip(v*im.shape[0],0,im.shape[0]-1).astype(int),np.clip(u*im.shape[1],0,im.shape[1]-1).astype(int)].reshape(540,960,3)
px=np.where(ok[...,None],px,30); Image.fromarray(px.astype('uint8')).save(D+'warp.png')
