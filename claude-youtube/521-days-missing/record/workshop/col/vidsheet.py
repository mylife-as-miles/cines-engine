"""vidsheet.py OUT.jpg COLS WIDTH clip.mp4 f,f,f ...   frames of a clip side by side"""
import sys,cv2,numpy as np
o,c,w,p=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; fr=[int(v) for v in sys.argv[5].split(",")]
v=cv2.VideoCapture(p); n=int(v.get(7)); im=[]; i=0
while True:
    ok,f=v.read()
    if not ok: break
    if i in fr or (i==n-1 and -1 in fr): im.append(cv2.resize(f,(w,int(f.shape[0]*w/f.shape[1])),interpolation=cv2.INTER_AREA))
    i+=1
while len(im)%c: im.append(np.zeros_like(im[0]))
cv2.imwrite(o,np.vstack([np.hstack(im[k:k+c]) for k in range(0,len(im),c)]),[1,92]); print(i,"frames",len(im),"shown")
