"""reg.py a.png b.png: how far apart two pictures of one frame are, patch by patch (phase correlation of edges), in pixels of 1920."""
import sys, cv2, numpy as np
a,b=(cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2GRAY).astype(np.float32) for p in sys.argv[1:3])
b=cv2.resize(b,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_AREA) if a.shape!=b.shape else b
def e(x):
    x=np.log(x+4); x=x-cv2.GaussianBlur(x,(0,0),12); g=np.hypot(cv2.Sobel(x,cv2.CV_32F,1,0),cv2.Sobel(x,cv2.CV_32F,0,1)); return np.minimum(g,np.percentile(g,99))
A,B=e(a),e(b)
for n,(x0,y0,x1,y1) in dict(closet=(0,200,230,900),closet_right=(120,0,600,760),garland=(590,0,1260,70),shelf=(940,130,1200,260),lamp=(960,270,1070,450),chest_top=(600,430,900,520),chest_left=(600,470,720,770),
    desk=(1000,420,1260,520),window_left=(1400,0,1500,390),window_right=(1800,0,1920,400),sill=(1390,330,1880,430),rug=(490,760,880,1070),bedfoot=(860,960,1200,1080)).items():
    p,q=A[y0:y1,x0:x1],B[y0:y1,x0:x1]; w=cv2.createHanningWindow((x1-x0,y1-y0),cv2.CV_32F)
    (dx,dy),r=cv2.phaseCorrelate(p,q,w); print(f"{n:13s} dx {dx:+.2f} dy {dy:+.2f} strength {r:.2f}")
