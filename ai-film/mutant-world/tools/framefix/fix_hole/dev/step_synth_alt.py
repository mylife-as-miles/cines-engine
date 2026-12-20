import sys; sys.path.insert(0,'/dev/shm/mw/fix_hole/dev')
import numpy as np, cv2
from common import *
P=np.load('dev/plate4.npy'); src=np.load('dev/src4.npy')
H,W=1080,1920
S=np.zeros((H,W),np.uint8)
poly=np.array([[800,486],[1100,486],[1140,520],[1140,700],[1100,700],[1050,660],[1045,770],[885,770],[880,660],[800,660],[760,620],[760,520]],np.int32)
cv2.fillPoly(S,[poly],1)
valid=((src>0)&(S==0)).astype(np.uint8)
# 0) small holes in plate outside S: inpaint (Telea) from valid plate
hole_area=np.zeros((H,W),np.uint8)
# interior union of sharp frames
U=np.zeros((H,W),np.uint8)
for f in [2177,2179,2181,2183,2185]: U|=hole_interior(fr(f))
small=((src==0)&(S==0)&(U>0)).astype(np.uint8)
P8=np.clip(P,0,255).astype(np.uint8)
P8=cv2.inpaint(P8,cv2.dilate(small,np.ones((3,3),np.uint8)),9,cv2.INPAINT_TELEA)
P=P8.astype(np.float32)
# 1) horizontal copy for field/horizon/sky rows
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
left=cv2.remap(P,xx-240,yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
right=cv2.remap(P,xx-380,yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
wl=np.clip((950-xx)/30.,0,1)
horiz=left*wl[...,None]+right*(1-wl[...,None])
# 2) perspective zoom-copy for the track apex, bottom-up, about VP_t
xv,yv=950.,623.
r=1.3
Z=P.copy()
need=(S>0)&(yy>=yv+4)
filled=(~need).astype(np.uint8)
blurP=cv2.GaussianBlur(Z,(0,0),0.6)
for y in range(780,int(yv)+3,-1):
    cols=np.nonzero(need[y])[0]
    if len(cols)==0: continue
    sy=yv+(y-yv)*r; sx=xv+(cols-xv)*r
    # sample from current Z (rows below already filled)
    vals=cv2.remap(cv2.GaussianBlur(Z[max(0,int(sy)-6):int(sy)+8],(0,0),0.6),
                   (sx).astype(np.float32).reshape(1,-1),(np.full(len(cols),sy-max(0,int(sy)-6),np.float32)).reshape(1,-1),cv2.INTER_LINEAR)
    Z[y,cols]=vals.reshape(-1,3)
zoom=Z
# blend: apex region uses zoom for y>=640, horiz above 620, ramp between
wz=np.clip((yy-645)/60.,0,1)**1.5
# restrict zoom to the path triangle (apex xv,yv; edges through (805,790) and (1105,790)) + margin
kl=(770-xv)/(790-yv); kr=(1140-xv)/(790-yv)
dl=(xx-(xv+kl*(yy-yv)))  # >0 right of left edge
dr=((xv+kr*(yy-yv))-xx)  # >0 left of right edge
tri=np.clip(np.minimum(dl,dr)/14.+1.0,0,1)
wz=wz*tri
# also restrict zoom to central columns (field far left/right of apex fine either way)
synth=horiz*(1-wz[...,None])+zoom*wz[...,None]
# 3) low-frequency correction from ring around S
Sd=cv2.dilate(S,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31)))
ring=((Sd>0)&(S==0)&(src>0)).astype(np.float32)
res=(P-synth)*ring[...,None]
sig=18
num=cv2.GaussianBlur(res,(0,0),sig); den=cv2.GaussianBlur(ring,(0,0),sig)
for it in range(3):
    pass
corr=num/np.maximum(den,1e-3)[...,None]
# smooth extrapolation further inside: repeat with larger sigma where den small
num2=cv2.GaussianBlur(res,(0,0),45); den2=cv2.GaussianBlur(ring,(0,0),45)
corr2=num2/np.maximum(den2,1e-4)[...,None]
a=np.clip(den/0.05,0,1)[...,None]
corr=corr*a+corr2*(1-a)
synth_c=synth+corr
# 4) composite into plate with feather
Sf=cv2.GaussianBlur(S.astype(np.float32),(0,0),4)
Sf=np.maximum(Sf,S.astype(np.float32)*0)  # soft edge straddling boundary
Sf=cv2.GaussianBlur(cv2.dilate(S,np.ones((7,7),np.uint8)).astype(np.float32),(0,0),4)
out=P*(1-Sf[...,None])+synth_c*Sf[...,None]
np.save('dev/plate5_alt.npy',np.clip(out,0,255).astype(np.float32))
# extend plate beyond its valid area (smooth extrapolation) for rim-adjacent fills
validall=((src>0)|(S>0)).astype(np.uint8)
validall=cv2.erode(validall,np.ones((3,3),np.uint8))
q=0.25
o8=np.clip(out,0,255).astype(np.uint8)
small_o=cv2.resize(o8,None,fx=q,fy=q,interpolation=cv2.INTER_AREA)
small_v=cv2.resize(validall,None,fx=q,fy=q,interpolation=cv2.INTER_NEAREST)
ext=cv2.inpaint(small_o,(1-small_v).astype(np.uint8),15,cv2.INPAINT_TELEA)
ext=cv2.resize(ext,(W,H),interpolation=cv2.INTER_LINEAR).astype(np.float32)
vf=cv2.GaussianBlur(validall.astype(np.float32),(0,0),1.5)
full=out*vf[...,None]+ext*(1-vf[...,None])
np.save('dev/plate_full_alt.npy',np.clip(full,0,255).astype(np.float32))
np.save('dev/plate_valid_alt.npy',validall)
cv2.imwrite('dev/alt_a.jpg',np.clip(full[150:620,420:1460],0,255).astype(np.uint8)[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,93])
cv2.imwrite('dev/alt_b.jpg',np.clip(full[560:960,420:1460],0,255).astype(np.uint8)[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,93])
x0,y0,x1,y1=600,400,1320,860
c=np.clip(np.vstack([np.hstack([out[y0:y1,x0:x1],P[y0:y1,x0:x1]]),np.hstack([horiz[y0:y1,x0:x1],zoom[y0:y1,x0:x1]])]),0,255).astype(np.uint8)
cv2.imwrite('dev/alt_synth.jpg',c[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,92])
