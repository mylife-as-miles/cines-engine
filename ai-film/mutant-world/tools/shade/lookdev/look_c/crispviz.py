import cv2, numpy as np, time
cv2.setNumThreads(1)
L=[int(x) for x in open('/dev/shm/mw/test/LIST.txt').read().split()]
tiles=[]
for f in L:
    im=cv2.imread(f'/dev/shm/mw/test/f_{f:04d}.png')
    t=time.time()
    y=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)
    def gm(a):
        gx=cv2.Sobel(a,cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(a,cv2.CV_32F,0,1,ksize=3); return np.sqrt(gx*gx+gy*gy)
    g1=gm(cv2.GaussianBlur(y,(0,0),0.8))
    y4=cv2.resize(y,(480,270),interpolation=cv2.INTER_AREA)
    g3=gm(cv2.GaussianBlur(y4,(0,0),0.8))/4.0
    g1s=cv2.resize(g1,(480,270),interpolation=cv2.INTER_AREA)
    E1=cv2.GaussianBlur(g1s,(0,0),3); E3=cv2.GaussianBlur(g3,(0,0),3)
    R=E1/(E3+0.5)
    bh=cv2.morphologyEx(y,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
    line=(bh>18).astype(np.float32)*(g1>25)
    ld=cv2.GaussianBlur(cv2.resize(line,(480,270),interpolation=cv2.INTER_AREA),(0,0),3)
    dt=time.time()-t
    small=cv2.resize(im,(480,270),interpolation=cv2.INTER_AREA).astype(np.float32)*0.45
    vis=small.copy()
    act=E3>1.0
    vis[...,2]+=np.where(act,np.clip((3.0-R)*80,0,140),0)
    vis[...,1]+=np.where(act,np.clip((R-2.0)*80,0,140),0)
    vis[...,0]+=np.clip(ld*800,0,140)
    vis=np.clip(vis,0,255).astype(np.uint8)
    S=float(np.median(R[act])) if act.any() else 0
    cv2.putText(vis,f'{f} R{S:.2f} {dt*1000:.0f}ms',(6,22),cv2.FONT_HERSHEY_SIMPLEX,0.6,(255,255,255),2)
    tiles.append(vis)
while len(tiles)%4: tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite('/dev/shm/mw/look_c/crispviz.jpg',np.vstack([np.hstack(tiles[i:i+4]) for i in range(0,len(tiles),4)]),[cv2.IMWRITE_JPEG_QUALITY,80])
