import sys, json; sys.path.insert(0,'/dev/shm/mw/fix_hole/dev')
import numpy as np, cv2
from common import *
from step_align import warpP
P=np.load('dev/plate_full.npy')
k=lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
ENV=np.array([[600,640],[700,590],[800,540],[900,498],[1000,468],[1100,438],[1195,436],[1185,470],[1080,512],[980,548],[880,582],[780,618],[680,652],[600,664]],np.int32)
LUCY=[np.array([[770,540],[870,505],[1060,480],[1065,535],[1000,555],[870,560],[800,605],[770,605]],np.int32)]
im=fr(2195)
env=np.zeros((1080,1920),np.uint8); cv2.fillPoly(env,[ENV],1)
luc=np.zeros_like(env); cv2.fillPoly(luc,LUCY,1)
f=im.astype(np.float32)+1
red=(f[...,0]/f[...,1]>1.5)|(f.mean(2)<60)
openings=(env>0)&~red
bg=openings&(luc==0)&(cv2.erode(openings.astype(np.uint8),k(3))>0)
print('bg px',bg.sum())
g=im.astype(np.float32)
# coarse at half res
P2=cv2.resize(P,None,fx=0.5,fy=0.5,interpolation=cv2.INTER_AREA)
g2=cv2.resize(g,None,fx=0.5,fy=0.5,interpolation=cv2.INTER_AREA)
bg2=cv2.resize(bg.astype(np.uint8),None,fx=0.5,fy=0.5,interpolation=cv2.INTER_NEAREST)>0
res=[]
for sig in [3.0,4.5,6.0]:
    Pb=cv2.GaussianBlur(P2,(0,0),sig/2)
    for s in np.arange(0.86,1.021,0.02):
        for ty in range(-30,11,3):
            for tx in range(-40,21,4):
                w=warpP(Pb,s,tx,ty,q=0.5)
                e=np.minimum(np.abs(w[bg2]-g2[bg2]).sum(1),90).mean()
                res.append((e,sig,s,tx,ty))
res.sort(); print(res[:8])
e,sig,s,tx,ty=res[0]
best=None
Pb=cv2.GaussianBlur(P,(0,0),sig)
for s2 in np.arange(s-0.02,s+0.021,0.005):
    for ty2 in np.arange(ty-3,ty+3.1,1):
        for tx2 in np.arange(tx-4,tx+4.1,1):
            w=warpP(Pb,s2,tx2,ty2)
            e=np.minimum(np.abs(w[bg]-g[bg]).sum(1),90).mean()
            if best is None or e<best[0]: best=(e,sig,s2,tx2,ty2)
print('fine',best)
json.dump(dict(err=float(best[0]),sigma=float(best[1]),s=float(best[2]),tx=float(best[3]),ty=float(best[4])),open('dev/align2195.json','w'))
w=warpP(Pb,best[2],best[3],best[4])
x0,y0,x1,y1=700,440,1150,640
vis=g.copy(); vis[~(env>0)]*=0.5
t=np.vstack([g[y0:y1,x0:x1],w[y0:y1,x0:x1],np.where(env[...,None]>0,w,g*0.5)[y0:y1,x0:x1]])
cv2.imwrite('dev/v.jpg',cv2.resize(np.clip(t,0,255).astype(np.uint8)[:,:,::-1],None,fx=2,fy=2),[cv2.IMWRITE_JPEG_QUALITY,90])
