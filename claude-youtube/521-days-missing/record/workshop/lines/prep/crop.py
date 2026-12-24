# crop.py CLIP frames x0,y0,x1,y1 (1920x1080) scale cols DST
import sys,cv2,numpy as np
f,I,b,k,co,dst=sys.argv[1],[int(v) for v in sys.argv[2].split(',')],[int(v) for v in sys.argv[3].split(',')],float(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
c=cv2.VideoCapture(f); F=[]; i=0
while 1:
    o,x=c.read()
    if not o: break
    if i in I: y=cv2.resize(x[b[1]:b[3],b[0]:b[2]],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); cv2.putText(y,str(i),(6,18),0,.5,(255,255,255),1,cv2.LINE_AA); F.append(y)
    i+=1
while len(F)%co: F.append(F[0]*0)
cv2.imwrite(dst,np.vstack([np.hstack(F[k:k+co]) for k in range(0,len(F),co)]))
