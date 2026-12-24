"""The player's mother's sweater in our three pictures: teal -> pale wool, so she reads as the woman in the real clips."""
import cv2,numpy as np
I="$WORK/title/mother/"; O="/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/gamer_room/"
P={"color_parent_call":([(630,420),(1290,420),(1290,1079),(630,1079)],1.0),"color_parent":([(520,240),(960,240),(1040,330),(1040,870),(520,870)],1.0),"color_ear":([(780,700),(1040,700),(1600,1079),(780,1079)],1.0)}
o=[]
for n,(poly,k) in P.items():
    a=cv2.imread(I+n+".png",cv2.IMREAD_UNCHANGED).astype(np.float32); top=65535. if a.max()>255 else 255.; a/=top; b=a[...,:3]
    hsv=cv2.cvtColor(b,cv2.COLOR_BGR2HSV); h,s=hsv[...,0],hsv[...,1]
    r=np.zeros(h.shape,np.float32); cv2.fillPoly(r,[np.array(poly,np.int32)],1.)
    m=r*np.clip((h-160)/8,0,1)*np.clip((214-h)/5,0,1)*np.clip((s-.26)/.16,0,1)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5))); m=cv2.GaussianBlur(m,(0,0),1.2)[...,None]
    lin=np.where(b<=.04045,b/12.92,((b+.055)/1.055)**2.4)
    y=(lin*np.array([.35,.60,.05],np.float32)).sum(-1,keepdims=True)
    c=y*np.array([.70,.94,1.12],np.float32)*1.62*k
    out=lin*(1-m)+c*m
    e=np.where(out<=.0031308,out*12.92,1.055*np.clip(out,1e-6,None)**(1/2.4)-.055); q=a.copy(); q[...,:3]=np.clip(e,0,1)
    cv2.imwrite(O+n+".png",np.round(q*top).astype(np.uint16 if top>255 else np.uint8)); o.append(cv2.resize(q[...,:3],(960,540)))
cv2.imwrite(I+"look.jpg",np.round(np.vstack([np.hstack(o[:2]),np.hstack([o[2],o[2]*0])])*255).astype(np.uint8))
