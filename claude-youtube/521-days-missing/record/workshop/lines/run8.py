# 8 consecutive frames of a small clip, as one sheet, and the frame-to-frame change
import sys,cv2,numpy as np
src,dst,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]); c=cv2.VideoCapture(src); a=[]
while True:
    ok,f=c.read()
    if not ok: break
    a.append(f)
print(len(a)," ".join("%.1f"%np.abs(a[i+1].astype(int)-a[i]).mean() for i in range(len(a)-1)))
while len(a)%cols: a.append(np.zeros_like(a[0]))
cv2.imwrite(dst,np.vstack([np.hstack(a[i:i+cols]) for i in range(0,len(a),cols)]))
