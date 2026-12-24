"""The last picture: the girl against the bright window. Hair no longer bridges to the hood; she goes towards a silhouette, as a figure before a window does."""
import cv2,numpy as np,sys
D="$WORK/title/dawn/"
a=cv2.imread(D+"orig.png",cv2.IMREAD_UNCHANGED)[...,:3]; top=65535. if a.dtype==np.uint16 else 255.; a=a.astype(np.float32)/top
f=520/900.; P=lambda pts:np.array([[520+x*f,460+y*f] for x,y in pts],np.float32)          # points of the enlarged crop
def poly(pts,soft):
    m=np.zeros((2160,3840),np.float32); cv2.fillPoly(m,[np.int32(P(pts)*2)],1.); m=cv2.resize(m,(1920,1080),interpolation=cv2.INTER_AREA); return cv2.GaussianBlur(m,(0,0),soft)[...,None]
# background rows, taken from the clear glass right of the hood
x0,x1=int(520+705*f),int(520+742*f); row=np.median(a[:,x0:x1],1,keepdims=True); row=cv2.GaussianBlur(row,(1,9),0).reshape(1080,1,3); bg=np.repeat(row,1920,1)
gap=poly([(404,176),(420,205),(440,232),(470,250),(520,258),(560,262),(592,256),(600,240),(606,226),(618,214),(600,200),(560,196),(545,200),(520,208),(470,212),(440,214),(418,200)],.8)
b=a*(1-gap)+bg*gap
# who she is: grabcut, seeded
r=np.full((1080,1920),cv2.GC_BGD,np.uint8); r[640:965,560:985]=cv2.GC_PR_BGD
def seed(pts,v): cv2.fillPoly(r,[np.int32(P(pts))],v)
seed([(195,200),(215,110),(270,75),(330,75),(390,120),(412,205),(440,245),(520,262),(594,262),(612,222),(640,212),(700,290),(762,310),(760,380),(700,470),(690,560),(728,700),(700,800),(560,850),(420,850),(330,800),(280,700),(240,745),(85,725),(75,700),(190,500),(180,470)],cv2.GC_PR_FGD)
seed([(230,200),(250,120),(330,110),(385,220),(350,240),(230,300)],cv2.GC_FGD); seed([(340,270),(560,290),(640,260),(700,310),(700,430),(670,560),(700,700),(660,780),(500,820),(400,740),(320,650),(330,560),(250,480),(260,380)],cv2.GC_FGD); seed([(215,530),(300,590),(230,690),(120,700)],cv2.GC_FGD)
u=np.round(np.clip(b,0,1)*255).astype(np.uint8); cv2.grabCut(u,r,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
m=((r==1)|(r==3)).astype(np.float32); n,l,s,_=cv2.connectedComponentsWithStats((m>0).astype(np.uint8)); m=(l==1+np.argmax(s[1:,4])).astype(np.float32); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5)))
cv2.imwrite(D+"mask.png",(m*255).astype(np.uint8)); m=cv2.GaussianBlur(m,(0,0),1.1)[...,None]
lin=np.where(b<=.04045,b/12.92,((b+.055)/1.055)**2.4)
y=np.mgrid[0:1080,0:1920][0][...,None].astype(np.float32)
k=np.array([.20,.165,.150],np.float32)*float(sys.argv[1] if len(sys.argv)>1 else 1)                                 # BGR: cool and low, the light is behind her
edge=np.clip(1-cv2.distanceTransform((m[...,0]>.5).astype(np.uint8),cv2.DIST_L2,5)/9,0,1)[...,None]*np.clip((760-y)/200,0,1)
dark=lin*(k*(1+1.6*edge))
o=lin*(1-m)+dark*m
o=np.where(o<=.0031308,o*12.92,1.055*np.clip(o,1e-6,None)**(1/2.4)-.055)
cv2.imwrite(D+"out.png",np.round(np.clip(o,0,1)*top).astype(np.uint16 if top>255 else np.uint8))
v=np.round(np.clip(o,0,1)*255).astype(np.uint8); cv2.imwrite(D+"look.jpg",np.hstack([cv2.resize(v,(1280,720),interpolation=cv2.INTER_AREA),cv2.resize(v[460:980,520:1040],(720,720))]),[1,92])
