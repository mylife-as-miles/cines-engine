import sys, json; sys.path.insert(0,'/dev/shm/mw/fix_hole/dev')
import numpy as np, cv2
from common import *
P=np.load('dev/plate_full.npy'); PV=np.load('dev/plate_valid.npy')
CX,CY=962.,600.
def warpP(img,s,tx,ty,q=1.0,interp=cv2.INTER_LINEAR):
    M=np.array([[s,0,(CX-s*CX+tx)*q],[0,s,(CY-s*CY+ty)*q]],np.float32)
    h,w=img.shape[:2]
    return cv2.warpAffine(img,M,(w,h),flags=interp,borderMode=cv2.BORDER_REFLECT)
def bg_mask(im,I):
    k=lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
    ol,_,_=oil_local(im)
    E=(oil_lab(im)|ol|sky_dark(im)).astype(np.uint8)
    E=cv2.dilate(E,k(10))
    Z=cv2.dilate(zone(),k(40))
    return (cv2.erode(I,k(12))>0)&(E==0)&(Z==0)&(cv2.erode(PV,k(6))>0)
def interior_for(f,im):
    if f>=2193: return hole_interior(im,(930,600),(200,40))
    return hole_interior(im)
if __name__=='__main__':
    out={}
    q=0.5
    for f in DRAW[:-1]:   # 2195 handled separately
        im=fr(f); I=interior_for(f,im)
        B=bg_mask(im,I)
        g=cv2.cvtColor(im,cv2.COLOR_RGB2GRAY).astype(np.float32)
        gp=cv2.cvtColor(np.clip(P,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)
        gs=cv2.resize(g,None,fx=q,fy=q,interpolation=cv2.INTER_AREA)
        ps0=cv2.resize(gp,None,fx=q,fy=q,interpolation=cv2.INTER_AREA)
        Bs=cv2.resize(B.astype(np.uint8),None,fx=q,fy=q,interpolation=cv2.INTER_NEAREST)>0
        best=None
        for sig in [0,1,2,3,4,6,8]:
            ps=cv2.GaussianBlur(ps0,(0,0),max(sig*q,0.01)) if sig>0 else ps0
            gsb=cv2.GaussianBlur(gs,(0,0),1.0); psb=cv2.GaussianBlur(ps,(0,0),1.0)
            for s in np.arange(0.97,1.0401,0.01):
                for ty in range(-8,9,2):
                    for tx in range(-6,7,3):
                        w=warpP(psb,s,tx,ty,q)
                        d=np.abs(w-gsb)[Bs]
                        e=np.minimum(d,25).mean()
                        if best is None or e<best[0]: best=(e,sig,s,tx,ty)
        # refine
        e0,sig,s,tx,ty=best
        for sig2 in [max(0,sig-0.5),sig,sig+0.5]:
            ps=cv2.GaussianBlur(ps0,(0,0),max(sig2*q,0.01)) if sig2>0 else ps0
            gsb=cv2.GaussianBlur(gs,(0,0),1.0); psb=cv2.GaussianBlur(ps,(0,0),1.0)
            for s2 in np.arange(s-0.008,s+0.0081,0.004):
                for ty2 in np.arange(ty-2,ty+2.01,0.5):
                    for tx2 in np.arange(tx-2,tx+2.01,1.0):
                        w=warpP(psb,s2,tx2,ty2,q)
                        e=np.minimum(np.abs(w-gsb)[Bs],25).mean()
                        if e<best[0]: best=(e,sig2,s2,tx2,ty2)
        out[f]=dict(err=float(best[0]),sigma=float(best[1]),s=float(best[2]),tx=float(best[3]),ty=float(best[4]))
        print(f,out[f],flush=True)
    json.dump(out,open('dev/align.json','w'),indent=1)
