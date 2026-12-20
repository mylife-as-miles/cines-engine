import sys, json; sys.path.insert(0,'/dev/shm/mw/fix_hole/dev')
import numpy as np, cv2
from common import *
from step_align import warpP
P=np.load('dev/plate_full.npy')
k=lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
ENV=np.array([[600,640],[700,590],[800,540],[900,498],[1000,468],[1100,438],[1195,436],[1185,470],[1080,512],[980,548],[880,582],[780,618],[680,652],[600,664]],np.int32)
LUCY=[np.array([[832,512],[862,512],[862,596],[832,596]],np.int32),
      np.array([[884,500],[985,500],[985,560],[884,560]],np.int32),
      np.array([[1008,488],[1068,488],[1068,530],[1008,530]],np.int32)]
im=fr(2195)
env=np.zeros((1080,1920),np.uint8); cv2.fillPoly(env,[ENV],1)
luc=np.zeros_like(env); cv2.fillPoly(luc,LUCY,1)
rim=rim_mask(im).astype(np.uint8)
openings=(env>0)&(rim==0)
bg=openings&(cv2.dilate(luc,k(4))==0)&(cv2.erode(openings.astype(np.uint8),k(2))>0)
g=im.astype(np.float32)
best=None
for sig in [2.5,3.5,4.5]:
    Pb=cv2.GaussianBlur(P,(0,0),sig)
    for s in np.arange(0.93,1.001,0.01):
        for ty in range(-16,7,2):
            for tx in range(-8,9,4):
                w=warpP(Pb,s,tx,ty)
                e=np.abs(w[bg]-g[bg]).sum(1)
                e=np.minimum(e,90).mean()
                if best is None or e<best[0]: best=(e,sig,s,tx,ty)
print(best)
json.dump(dict(err=float(best[0]),sigma=float(best[1]),s=float(best[2]),tx=float(best[3]),ty=float(best[4])),open('dev/align2195.json','w'))
import build
a=json.load(open('dev/align2195.json'))
Pf=cv2.GaussianBlur(warpP(P,a['s'],a['tx'],a['ty']),(0,0),a['sigma'])
Pc=build.color_match(im,Pf,bg)
# Lucy pixels: inside the polygons, within the openings (closed so dark Lucy pixels count)
opc=cv2.morphologyEx(openings.astype(np.uint8),cv2.MORPH_CLOSE,k(6))>0
D=np.abs(cv2.GaussianBlur(g,(0,0),1.2)-cv2.GaussianBlur(Pc,(0,0),1.2)).sum(2)
L=((luc>0)&(env>0)&((D>30)|opc)).astype(np.uint8)
L=cv2.dilate(L,k(3))&env
# never paint the red rim strands that are clearly rim (red & not dark-blue), unless inside Lucy polygons and dark
redrim=(rim>0)&~((luc>0)&(labsplit(im)[2]<12))
I=(opc|(L>0)).astype(np.uint8)
fill=build.residual_fill(im,Pc,L,I)
alpha=cv2.GaussianBlur(L.astype(np.float32),(0,0),1.2)*(1-cv2.GaussianBlur(redrim.astype(np.float32),(0,0),0.7))
alpha=np.clip(alpha,0,1)
np.savez_compressed('dev/keys/2195.npz',alpha=(alpha*255).round().astype(np.uint8),fill=np.clip(fill,0,255).round().astype(np.uint8),L=L)
out=(im*(1-alpha[...,None])+fill*alpha[...,None]).round().astype(np.uint8)
x0,y0,x1,y1=600,400,1260,640
t=np.vstack([im[y0:y1,x0:x1],out[y0:y1,x0:x1]])[:,:,::-1]
cv2.imwrite('dev/v.jpg',cv2.resize(t,None,fx=1.5,fy=1.5,interpolation=cv2.INTER_CUBIC),[cv2.IMWRITE_JPEG_QUALITY,93])
