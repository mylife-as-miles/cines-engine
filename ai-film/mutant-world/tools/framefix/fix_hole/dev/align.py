import sys; sys.path.insert(0,'/dev/shm/mw/fix_hole/dev')
import numpy as np, cv2
from common import *
def interior2(im, f):
    m=hole_interior(im)
    if m.sum()>800000 or m.sum()<20000:
        # fallback ellipse/ manual
        m=np.zeros(im.shape[:2],np.uint8)
        if f<2177: cv2.ellipse(m,(950,560),(380,330),0,0,360,1,-1)
    return m
def warp(im,s,tx,ty,cx=960,cy=540,flags=cv2.INTER_LINEAR):
    M=np.array([[s,0,cx-s*cx+tx],[0,s,cy-s*cy+ty]],np.float32)
    return cv2.warpAffine(im,M,(im.shape[1],im.shape[0]),flags=flags,borderMode=cv2.BORDER_REFLECT)
if __name__=='__main__':
    ref=fr(2183); refm=interior2(ref,2183)
    q=0.5
    def prep(im): return cv2.GaussianBlur(cv2.resize(im,None,fx=q,fy=q,interpolation=cv2.INTER_AREA).astype(np.float32),(0,0),2.5)
    R=prep(ref)
    bz=body_zone()
    for f in DRAW:
        im=fr(f); m=interior2(im,f)
        mask=((m>0)&(refm>0)&(bz==0)).astype(np.uint8)
        mask=cv2.erode(mask,np.ones((25,25),np.uint8))
        mk=cv2.resize(mask,None,fx=q,fy=q,interpolation=cv2.INTER_NEAREST)>0
        C=prep(im)
        best=None
        for s in np.arange(0.96,1.061,0.005):
            for ty in np.arange(-16,17,2):
                for tx in np.arange(-16,17,2):
                    W=warp(C,s,tx*q,ty*q,960*q,540*q)  # maps frame -> ref coords? (sample C at M^-1)
                    e=np.minimum(np.abs(W-R).sum(2),40)[mk].mean()
                    if best is None or e<best[0]: best=(e,s,tx,ty)
        print(f,'err %.2f s %.3f tx %d ty %d'%best, flush=True)
