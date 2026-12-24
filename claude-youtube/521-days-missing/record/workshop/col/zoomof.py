"""zoomof.py SHOT PICTURE: how much a finished shot enlarges its picture at its first, middle and last frame (features far away)"""
import sys,os,cv2,numpy as np
cv2.setNumThreads(1); R="/home/user/cines-engine/claude-youtube/521-days-missing/"; os.chdir(R)
c=cv2.VideoCapture(f"out/film/shots/{sys.argv[1]}.mp4"); n=int(c.get(7)); p=cv2.imread(sys.argv[2],0); p=cv2.resize(p,(1920,1080)) if p.shape[1]!=1920 else p
eq=cv2.createCLAHE(3,(8,8)).apply; o=cv2.SIFT_create(6000); top=np.zeros_like(p); top[:int(float(sys.argv[3]) if len(sys.argv)>3 else 760)]=255; kp,dp=o.detectAndCompute(eq(p),top)
for i in (0,n//2,n-1):
    c.set(1,i); ok,f=c.read(); f=eq(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)); kf,df=o.detectAndCompute(f,top); m=[a for a,b in cv2.BFMatcher().knnMatch(dp,df,k=2) if a.distance<.7*b.distance]
    A,inl=cv2.estimateAffinePartial2D(np.float32([kp[a.queryIdx].pt for a in m]),np.float32([kf[a.trainIdx].pt for a in m]),ransacReprojThreshold=3); s=float(np.hypot(A[0,0],A[0,1])); print(sys.argv[1],i,"scale",round(s,4),"shift",A[:,2].round(1),int(inl.sum()),"of",len(m))
