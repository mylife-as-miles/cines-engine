# zoom.py FILE x0,y0,x1,y1 (in 960x540 units) scale gamma DST : an enlarged, lifted crop with a grid, to trace outlines by hand
import sys,cv2,numpy as np
f,b,k,g,dst=sys.argv[1],[int(v) for v in sys.argv[2].split(',')],int(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
a=cv2.imread(f); a=cv2.resize(a,(1920,1080),interpolation=cv2.INTER_CUBIC) if a.shape[1]!=1920 else a
c=a[b[1]*2:b[3]*2,b[0]*2:b[2]*2]; c=((c/255.)**g*255).astype(np.uint8); c=cv2.resize(c,None,fx=k/2,fy=k/2,interpolation=cv2.INTER_CUBIC)
for x in range(b[0]-b[0]%10+10,b[2],10): cv2.line(c,((x-b[0])*k,0),((x-b[0])*k,c.shape[0]),(255,255,255) if x%50==0 else (110,110,110),1); cv2.putText(c,str(x),((x-b[0])*k+2,11),0,.4,(0,255,255),1)
for y in range(b[1]-b[1]%10+10,b[3],10): cv2.line(c,(0,(y-b[1])*k),(c.shape[1],(y-b[1])*k),(255,255,255) if y%50==0 else (110,110,110),1); cv2.putText(c,str(y),(2,(y-b[1])*k-2),0,.4,(0,255,255),1)
cv2.imwrite(dst,c)
