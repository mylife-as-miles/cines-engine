import numpy as np, cv2
def rim_mask(im):
    f=im.astype(np.float32)+1
    R,G,B=f[...,0],f[...,1],f[...,2]
    red=(R/G>2.0)&(R/B>2.0)&(R>60)
    ink=(f.mean(2)<45)
    return red|ink
def hole_interior(im, seed=(962,640), close=7):
    rim=rim_mask(im).astype(np.uint8)
    rim=cv2.morphologyEx(rim,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(close,close)))
    rim=cv2.dilate(rim,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    free=(1-rim).astype(np.uint8)
    n,lab=cv2.connectedComponents(free,connectivity=4)
    x,y=seed
    k=lab[y,x]
    if k==0: return None, rim
    m=(lab==k).astype(np.uint8)
    # fill islands (Lucy's red jacket etc.)
    cnts,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    out=np.zeros_like(m); cv2.drawContours(out,cnts,-1,1,-1)
    return out, rim
