import cv2, sys, numpy as np, subprocess
# strip.py CLIP T0 T1 STEP OUT [W] [COLS] : frames of a source clip with their times (private look)
clip,t0,t1,st,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
W=int(sys.argv[6]) if len(sys.argv)>6 else 480; C=int(sys.argv[7]) if len(sys.argv)>7 else 5
c=cv2.VideoCapture(clip); fps=c.get(cv2.CAP_PROP_FPS); w=c.get(3); h=c.get(4); H=int(W*h/w)
ims=[]; n=int(round((t1-t0)/st))+1
want=[int(round((t0+i*st)*fps)) for i in range(n)]
c.set(cv2.CAP_PROP_POS_FRAMES,want[0]); k=want[0]; j=0
while j<len(want):
    ok,im=c.read()
    if not ok: break
    if k==want[j]:
        a=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA); cv2.putText(a,f"{k/fps:.2f} #{k}",(6,16),0,.45,(0,255,255),1,cv2.LINE_AA); ims.append(a); j+=1
    k+=1
while len(ims)%C: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+C]) for i in range(0,len(ims),C)]),[1,85]); print(out,len(ims),fps,w,h)
