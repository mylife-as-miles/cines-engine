import cv2, numpy as np, sys
S='$WORK/win/'; r=[]
for t in sys.argv[1].split(','):
    a=cv2.imread(f'out/gfx3/still_v2-04-03b_{t}.png'); h=cv2.cvtColor(a,cv2.COLOR_BGR2HSV); m=(h[...,0]<15)&(h[...,1]>120)&(h[...,2]>110); y,x=np.nonzero(m); cx,cy=(int(x.mean()),int(y.mean())) if m.any() else (1089,605)
    if m.sum()>4000: cx,cy=1010,600
    print(t,'orange',m.sum(),'x',(x.min(),x.max()) if m.any() else '','y',(y.min(),y.max()) if m.any() else '','centre',a[cy-1:cy+2,cx-1:cx+2].mean((0,1))[::-1].round().tolist(),' 12 px beside',a[cy-1:cy+2,cx+11:cx+14].mean((0,1))[::-1].round().tolist())
    r.append(cv2.resize(a[max(0,cy-90):cy+90,max(0,cx-150):cx+150],(1000,600),interpolation=cv2.INTER_CUBIC))
r+= [np.zeros_like(r[0])]*(len(r)%2); cv2.imwrite(S+'s.png',np.vstack([np.hstack(r[i:i+2]) for i in range(0,len(r),2)]))
