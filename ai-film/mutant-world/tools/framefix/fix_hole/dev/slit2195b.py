import sys, json; sys.path.insert(0,'/dev/shm/mw/fix_hole/dev')
import numpy as np, cv2
from common import *
from step_align import warpP
import build
P=np.load('dev/plate_full.npy')
k=lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
ENV=np.array([[600,640],[700,590],[800,540],[900,498],[1000,468],[1100,438],[1195,436],[1185,470],[1080,512],[980,548],[880,582],[780,618],[680,652],[600,664]],np.int32)
POLYS=[
 [[843,516],[880,515],[900,510],[937,510],[937,537],[880,535],[843,533]],          # top streak
 [[918,512],[960,516],[1000,520],[1002,534],[990,545],[960,548],[925,549],[918,540]],        # body
 [[893,500],[932,500],[934,522],[893,522]],                              # mauve blob
 [[984,484],[1062,484],[1062,512],[1030,514],[1026,534],[986,534]],      # grey + purple blob
]
FULL=[[[790,544],[808,544],[807,570],[800,600],[794,614],[766,614],[772,590],[779,565]],
 [[831,528],[843,519],[878,519],[872,535],[866,560],[864,600],[828,604],[831,560]]]
RB=[[740,617],[760,613],[780,606],[795,601],[820,599],[838,597],[846,591],[855,588],[890,587],[890,650],[740,650]]
im=fr(2195); g=im.astype(np.float32)
env=np.zeros((1080,1920),np.uint8); cv2.fillPoly(env,[ENV],1)
luc=np.zeros_like(env); [cv2.fillPoly(luc,[np.array(p,np.int32)],1) for p in POLYS+FULL]
ful=np.zeros_like(env); [cv2.fillPoly(ful,[np.array(p,np.int32)],1) for p in FULL]
f=g+1
rg=f[...,0]/f[...,1]
red=(f[...,0]/f[...,2]>3.0)|(f.mean(2)<50)
openings=(env>0)&~red
a=json.load(open('dev/align2195.json'))
Pf=cv2.GaussianBlur(warpP(P,a['s'],a['tx'],a['ty']),(0,0),a['sigma'])
Lab=labsplit(im)
bg=openings&(cv2.dilate(luc,k(3))==0)&(Lab[0]>62)&(f[...,0]/f[...,2]<3.0)
Pc=build.color_match(im,Pf,bg)
# Lucy weight inside polygons: 1 for non-red, ramps to 0 for clearly red rim
rb=f[...,0]/f[...,2]
notred=np.clip((3.4-rb)/0.7,0,1)
L=(luc>0)
rb_m=np.zeros_like(env); cv2.fillPoly(rb_m,[np.array(RB,np.int32)],1)
Lp=L&(ful==0)
M=(notred>0.5)&Lp
# rim-classified bits that are enclosed by the Lucy polygons (not connected to rim outside) are Lucy too
nm=(~M).astype(np.uint8)
n,lab=cv2.connectedComponents(nm,connectivity=8)
touch=np.unique(lab[(~Lp)&(nm>0)])
encl=(nm>0)&~np.isin(lab,touch)
small=np.zeros_like(encl)
n2,lab2,st2,_=cv2.connectedComponentsWithStats(((nm>0)&Lp).astype(np.uint8),connectivity=8)
for i in range(1,n2):
    if st2[i,4]<40: small|=lab2==i
M=M|encl|small
M=cv2.morphologyEx(M.astype(np.uint8),cv2.MORPH_CLOSE,k(2))>0
M=M&Lp
wL=cv2.GaussianBlur(M.astype(np.float32),(0,0),1.0)*cv2.GaussianBlur(Lp.astype(np.float32),(0,0),1.0)
wF=cv2.GaussianBlur(ful.astype(np.float32),(0,0),2.0)
wL=np.maximum(wL,wF)*(1-cv2.GaussianBlur(rb_m.astype(np.float32),(0,0),0.7))
# residual correction from clean opening pixels near the Lucy region
ring=bg&(cv2.dilate(luc,k(25))>0)
r=(g-Pc)*ring[...,None]; rw=ring.astype(np.float32)
n1=cv2.GaussianBlur(r,(0,0),8); d1=cv2.GaussianBlur(rw,(0,0),8)
n2=cv2.GaussianBlur(r,(0,0),30); d2=cv2.GaussianBlur(rw,(0,0),30)
c1=n1/np.maximum(d1,1e-4)[...,None]; c2=n2/np.maximum(d2,1e-5)[...,None]
aa=np.clip(d1/0.08,0,1)[...,None]
fill=np.clip(Pc+np.clip(c1*aa+c2*(1-aa),-45,45),0,255)
# where the rim is partially mixed with Lucy (dark purple next to red), blend fill toward a rim-free version: keep simple
alpha=np.clip(wL,0,1)
np.savez_compressed('dev/keys/2195.npz',alpha=(alpha*255).round().astype(np.uint8),fill=fill.round().astype(np.uint8),L=L.astype(np.uint8))
out=(g*(1-alpha[...,None])+fill*alpha[...,None]).round().astype(np.uint8)
x0,y0,x1,y1=760,470,1080,620
vis=g.copy()
cv2.polylines(vis,[np.array(p,np.int32) for p in POLYS+FULL+[RB]],True,(0,255,0),1)
t=np.vstack([g[y0:y1,x0:x1],out[y0:y1,x0:x1].astype(np.float32)])
cv2.imwrite('dev/v.jpg',cv2.resize(np.clip(t,0,255).astype(np.uint8)[:,:,::-1],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC),[cv2.IMWRITE_JPEG_QUALITY,90])
