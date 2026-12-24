import cv2, numpy as np, sys
cv2.setNumThreads(1)
L=[int(x) for x in open('/dev/shm/mw/test/LIST.txt').read().split()]
def metric(bgr):
    y=cv2.cvtColor(bgr,cv2.COLOR_BGR2GRAY).astype(np.float32)
    h=cv2.resize(y,(960,540),interpolation=cv2.INTER_AREA)
    gf=cv2.magnitude(cv2.Sobel(h,cv2.CV_32F,1,0),cv2.Sobel(h,cv2.CV_32F,0,1))/8
    q=cv2.resize(y,(240,135),interpolation=cv2.INTER_AREA)
    gc=cv2.magnitude(cv2.Sobel(q,cv2.CV_32F,1,0),cv2.Sobel(q,cv2.CV_32F,0,1))/8/4
    gfm=cv2.dilate(gf,cv2.getStructuringElement(cv2.MORPH_RECT,(9,9)))
    gfm=cv2.resize(gfm,(240,135),interpolation=cv2.INTER_AREA)
    gcm=cv2.dilate(gc,cv2.getStructuringElement(cv2.MORPH_RECT,(3,3)))
    ratio=(gfm+0.3)/(gcm+0.3)
    act=gcm>1.0
    smear=(ratio<2.2)&act
    return float(act.mean()), float(smear.mean()), float(np.median(ratio[act])) if act.any() else 0
for f in L:
    im=cv2.imread(f'/dev/shm/mw/test/f_{f:04d}.png')
    a,s,r=metric(im)
    print(f, round(a,3), round(s,3), round(s/max(a,1e-3),3), round(r,2))
