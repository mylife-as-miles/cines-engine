import os, sys, numpy as np, cv2
on,off=[cv2.imread(p,cv2.IMREAD_UNCHANGED).astype(np.float32) for p in sys.argv[1:3]]
print("files", on.shape, off.shape, "depth 8 bit" if on.max()<=255 else "16 bit")
for nm,A in (("on",on),("off",off)):
    a=A[...,3]/255; rgb=A[...,:3]; ys,xs=np.where(a>0); print(nm,"covers x",xs.min(),xs.max(),"y",ys.min(),ys.max(),"| rgb where clear: max",rgb[a==0].max())
    m=((a>.12)&(a<.45)).astype(np.uint8); m=cv2.erode(m,np.ones((9,9),np.uint8))>0; hi=a-cv2.GaussianBlur(a,(0,0),2.0); print("  disc alpha grain sd %.4f"%hi[m].std(),"px",int(m.sum()))
    solid=(a>.995).astype(np.uint8); d,lab=cv2.distanceTransformWithLabels(1-solid,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); e=(a>.45)&(a<.95)&(d<1.8)
    L=rgb@np.array((.0722,.7152,.2126),np.float32); S=np.zeros(lab.max()+1,np.float32); S[lab[solid>0]]=L[solid>0]; q=L[e]-S[lab[e]]; print("  edge pixels",int(e.sum()),"luma against the solid neighbour: median %.0f p5 %.0f p95 %.0f"%(np.median(q),*np.percentile(q,(5,95))))
P=lambda A:A[...,:3]*A[...,3:]/255
d=np.abs(P(on)-P(off)).max(-1); ys,xs=np.where(d>6); print("strobe on/off differ in x",xs.min(),xs.max(),"y",ys.min(),ys.max()); far=np.ones(d.shape,bool); far[ys.min()-3:ys.max()+4,xs.min()-3:xs.max()+4]=False; print("largest difference elsewhere",d[far].max())
L=lambda A:P(A)@np.array((.0722,.7152,.2126),np.float32); print("where it blinks (luma change over 25): px",int(((L(on)-L(off))>25).sum()),"largest change %.0f"%(L(on)-L(off)).max())
