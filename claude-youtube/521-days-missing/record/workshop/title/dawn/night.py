"""The same repair in her room: the hair no longer runs as one thick band from the head to the hood; the wall stands between them."""
import cv2,numpy as np,os,shutil
R="/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/girl_room/"; D="$WORK/title/dawn/"
pts=[(389,90),(398,116),(428,140),(470,152),(520,161),(560,166),(597,161),(605,150),(603,130),(590,108),(572,92),(540,90),(470,100),(430,100),(405,90)]
o=[]
for n in("color_goodnight","color_goodnight_off"):
    if not os.path.exists(D+n+".png"): shutil.copy(R+n+".png",D+n+".png")
    a=cv2.imread(D+n+".png",cv2.IMREAD_UNCHANGED)[...,:3]; top=65535. if a.dtype==np.uint16 else 255.; a=a.astype(np.float32)/top
    m=np.zeros((2160,3840),np.float32); cv2.fillPoly(m,[np.int32([[2*(760+x/1.625),2*(320+y/1.625)] for x,y in pts])],1.); m=cv2.GaussianBlur(cv2.resize(m,(1920,1080),interpolation=cv2.INTER_AREA),(0,0),.8)[...,None]
    y0,y1=int(320+68/1.625),int(320+84/1.625)
    row=cv2.GaussianBlur(a[y0:y1].mean(0)[None],(61,1),0)                       # the wall just under the sill
    y=np.clip((np.arange(1080)-y1)/40.,0,1)[:,None,None]
    wall=row*(1-.30*y); g=np.random.default_rng(3).normal(0,.004,a.shape[:2]).astype(np.float32)[...,None]
    b=a*(1-m)+(wall+g)*m
    # soft shade where the wall goes behind the hood
    cv2.imwrite(R+n+".png",np.round(np.clip(b,0,1)*top).astype(np.uint16 if top>255 else np.uint8)); c=b[320:720,760:1160]; o.append(cv2.resize(np.clip(c*(1.6 if "off" in n else 1),0,1),(800,800),interpolation=cv2.INTER_CUBIC))
cv2.imwrite(D+"night.jpg",np.round(np.hstack(o)*255).astype(np.uint8),[1,92])
