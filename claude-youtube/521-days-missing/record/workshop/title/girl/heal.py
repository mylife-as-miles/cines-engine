import cv2,numpy as np
R="/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/safe_room/"
rng=np.random.default_rng(3)
for f in ("color_window.png","color_window_graded.png"):
    im=cv2.imread(R+f,cv2.IMREAD_UNCHANGED); a=im.astype(np.float32); print(f,im.shape,im.dtype)
    for x0,x1,y0,y1 in ((713,731,61,82),(956,974,69,90)):
        L=cv2.GaussianBlur(a[y0:y1,x0-10:x0-2],(1,3),0).mean(1,keepdims=True); Q=cv2.GaussianBlur(a[y0:y1,x1+2:x1+10],(1,3),0).mean(1,keepdims=True)
        u=np.linspace(0,1,x1-x0)[None,:,None]; fill=L*(1-u)+Q*u
        # keep the light edges: only rows of the rail itself, where the square is darker than its sides
        dark=np.clip((fill.mean(2)-a[y0:y1,x0:x1].mean(2)-6*(257 if im.dtype==np.uint16 else 1))/(6*(257 if im.dtype==np.uint16 else 1)),0,1); m=cv2.GaussianBlur(cv2.dilate(dark.astype(np.float32),np.ones((3,3),np.uint8)),(0,0),.8)[...,None]
        grain=a[y0:y1,x0-22:x0-4]-cv2.GaussianBlur(a[y0:y1,x0-22:x0-4],(0,0),1.5); a[y0:y1,x0:x1]=a[y0:y1,x0:x1]*(1-m)+(fill+grain)*m
    cv2.imwrite(R+f,np.clip(a+.0,0,65535 if im.dtype==np.uint16 else 255).round().astype(im.dtype))
b=cv2.imread(R+"color_window_graded.png")[30:120,680:1010]; cv2.imwrite("$WORK/title/girl/z.png",cv2.resize(b,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC))
