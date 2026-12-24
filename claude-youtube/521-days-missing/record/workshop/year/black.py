import cv2,numpy as np,sys
c=cv2.VideoCapture(sys.argv[1]); n=0; bad=[]
while True:
    ok,f=c.read()
    if not ok: break
    m=(f.max(-1)<4).astype(np.uint8); q,l,st,ce=cv2.connectedComponentsWithStats(m)
    bad+=[(n,st[i].tolist()) for i in range(1,q) if st[i,4]>f.shape[0]*f.shape[1]//1000]
    n+=1
print(n,"frames; black blocks:",bad)
