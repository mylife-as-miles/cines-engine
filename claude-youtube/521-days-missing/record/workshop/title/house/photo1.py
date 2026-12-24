"""photo1.py: the first house she sends: our own street house turned round, painted grey-blue under a slate roof, by day. Not a real house."""
import cv2,numpy as np
R="/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/"; O="$WORK/title/house/"
a=cv2.imread(R+"lake_town/color_year_aug.png")[:,::-1].astype(np.float32)/255
# daylight: lift, take the violet out
lin=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); lin*=np.array([1.75,2.15,2.05],np.float32)*1.35
lin=lin/(1+.35*lin)*1.25; b=np.where(lin<=.0031308,lin*12.92,1.055*np.clip(lin,0,None)**(1/2.4)-.055); b=np.clip(b,0,1)
hsv=cv2.cvtColor(b.astype(np.float32),cv2.COLOR_BGR2HSV); h,s,v=hsv[...,0],hsv[...,1],hsv[...,2]
H,W=h.shape; yy,xx=np.mgrid[0:H,0:W]
house=(xx>150)&(xx<1850)&(yy>380)&(yy<960)
wall=house&(h>24)&(h<62)&(s>.12); roof=house&((h<22)|(h>330))&(yy<690)&(s>.15)
wall=cv2.GaussianBlur(wall.astype(np.float32),(0,0),1.5)[...,None]; roof=cv2.GaussianBlur(roof.astype(np.float32),(0,0),1.5)[...,None]
g=(b*[.11,.59,.30]).sum(-1,keepdims=True)
b=b*(1-wall)+np.clip(g*np.array([1.00,.93,.84]),0,1)*wall
b=b*(1-roof)+np.clip(g*np.array([1.02,.98,.95])*.9,0,1)*roof
cv2.imwrite(O+"photo1.png",np.round(np.clip(b,0,1)*255).astype(np.uint8)[250:1010,80:1420])
c=cv2.imread(R+"house_exterior/color_approach_afternoon.png"); cv2.imwrite(O+"photo2.png",c[20:1060,60:1893])
x=np.zeros((760,2700,3),np.uint8); p=cv2.imread(O+"photo1.png"); x[:,:1340]=p; q=cv2.resize(cv2.imread(O+"photo2.png"),(1340,760)); x[:,1360:]=q
cv2.imwrite(O+"look.jpg",x)
