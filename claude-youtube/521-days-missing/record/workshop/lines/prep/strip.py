# strip.py CLIP first count step cols DST width : consecutive frames of a real clip
import sys,cv2,numpy as np
f,a,n,st,co,dst,w=sys.argv[1],*[int(v) for v in sys.argv[2:6]],sys.argv[6],int(sys.argv[7]) if len(sys.argv)>7 else 640
c=cv2.VideoCapture(f); F=[]; i=0
while 1:
    o,x=c.read()
    if not o: break
    if i>=a and (i-a)%st==0 and len(F)<n: y=cv2.resize(x,(w,w*9//16),interpolation=cv2.INTER_AREA); cv2.putText(y,'%d  %.2f'%(i,i/24),(6,16),0,.45,(255,255,255),1,cv2.LINE_AA); F.append(y)
    i+=1
while len(F)%co: F.append(F[0]*0)
cv2.imwrite(dst,np.vstack([np.hstack(F[k:k+co]) for k in range(0,len(F),co)]))
