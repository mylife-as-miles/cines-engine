import json,math,cv2,numpy as np
R="/home/user/cines-engine/claude-youtube/521-days-missing/"; O="$WORK/title/photos/fake/"
w,h=2048,1152; W=.42; cx,cy=.047,-.2645; k=w/W
img=np.zeros((h,w,3),np.float32); img[:]=(.02,.10,.035)
pr={}
for n,x,y,t,s in (("harmel_1",-.0155,-.2625,1.6,(.0915,.1064)),("harmel_2",.1090,-.2690,-3.2,(.0915,.1127))):
    p=cv2.cvtColor(cv2.imread(R+f"archive/media/photos/{n}_print.png"),cv2.COLOR_BGR2RGB).astype(np.float32)/255; p=p**2.2
    a=math.radians(t); c,q=math.cos(a),math.sin(a)
    C=[(-.5,.5),(.5,.5),(.5,-.5),(-.5,-.5)]
    dst=np.float32([[ (x+c*u*s[0]-q*v*s[1]-cx)*k+w/2, h/2-(y+q*u*s[0]+c*v*s[1]-cy)*k] for u,v in C])
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[p.shape[1],0],[p.shape[1],p.shape[0]],[0,p.shape[0]]]),dst)
    b=cv2.warpPerspective(p,M,(w,h),flags=cv2.INTER_AREA); m=cv2.warpPerspective(np.ones(p.shape[:2],np.float32),M,(w,h))[...,None]
    img=img*(1-m)+b*m
    pr["pair_"+n]=[[c,-q,0,x],[q,c,0,y],[0,0,1,.75],[0,0,0,1]]
np.savez(O+"photos_pair.npz",lamp=img*1.2,room=img*np.float32((.01,.02,.05)))
D=.9
json.dump(dict(res=[w,h],lens=36*D/W,top=.75,exposure=0.0,matrix=[[1,0,0,cx],[0,1,0,cy],[0,0,1,.75+D],[0,0,0,1]],prints=pr),open(O+"photos_pair.json","w"))
