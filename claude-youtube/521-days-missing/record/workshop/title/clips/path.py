import cv2, sys, numpy as np
# path.py CLIP x0,y0,x1,y1 : how the thing in this window moves from frame to frame (film pixels), and where that motion jerks
c=cv2.VideoCapture(sys.argv[1]); x0,y0,x1,y1=[int(v) for v in sys.argv[2].split(",")]; p=None; d=[]
while True:
    ok,f=c.read()
    if not ok: break
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
    if p is not None:
        m=np.zeros_like(p); m[y0:y1,x0:x1]=255
        a=cv2.goodFeaturesToTrack(p,300,.01,9,mask=m); b,ok2,_=cv2.calcOpticalFlowPyrLK(p,g,a,None,winSize=(31,31),maxLevel=4)
        v=(b-a)[ok2.ravel()==1].reshape(-1,2); d.append([*np.median(v,0), abs(g.astype(float).mean()-p.astype(float).mean())])
    p=g
d=np.array(d); j=np.abs(np.diff(d[:,:2],axis=0)).max(1)
print("moves x",np.round(d[:,0],1).tolist()); print("moves y",np.round(d[:,1],1).tolist()); print("largest change of speed",j.max().round(2),"at",int(j.argmax()),"; median",np.median(j).round(2)); print("largest light step",d[:,2].max().round(2),"at",int(d[:,2].argmax()))
