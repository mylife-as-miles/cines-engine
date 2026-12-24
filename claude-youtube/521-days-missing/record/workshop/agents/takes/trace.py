import cv2,numpy as np,json
im=cv2.imread("out/stages/house_exterior/color_wide_amber0.png").astype(np.float32); y=im.mean(2); hp=y-cv2.GaussianBlur(y,(0,0),5)
def fit(pts,win,deg=3,it=8,x0=None,x1=None,mode="pos"):
    p=np.array(pts,float); X0=int(p[0,0] if x0 is None else x0); X1=int(p[-1,0] if x1 is None else x1); xs=np.arange(X0,X1+1)
    c=np.polyfit(p[:,0],p[:,1],min(2,len(p)-1)); 
    for k in range(it):
        w=max(win*(1-k/it),2.0); yc=np.polyval(c,xs); X,Y,W=[],[],[]
        for x,yy in zip(xs,yc):
            a,b=int(yy-w-1),int(yy+w+2)
            if a<0 or b>=1080: continue
            v=np.maximum(hp[a:b,x],0)**2; s=v.sum()
            if s>25: X.append(x); Y.append((v*np.arange(a,b)).sum()/s); W.append(min(s,2000)**.5)
        X,Y,W=map(np.array,(X,Y,W)); c=np.polyfit(X,Y,deg if k>1 else 2,w=W)
    r=Y-np.polyval(c,X); return c,xs,len(X),np.median(np.abs(r))
if __name__=="__main__":
    res={}
    for n,pts,win in (("up_left",[(120,2),(700,262.7),(784,296),(1121,413),(1286.7,462.7),(1392,489)],6),("up_right",[(1394,492),(1509,554),(1636,600.8)],6),("drop",[(908,667),(1080,632),(1219,600),(1385,546)],6)):
        c,xs,m,e=fit(pts,win); res[n]=c.tolist(); print(n,"columns",m,"of",len(xs),"spread %.2f"%e,"ends",(xs[0],round(np.polyval(c,xs[0]),1)),(xs[-1],round(np.polyval(c,xs[-1]),1)))
    # the bundle of three: rows of a band straightened along a first guess
    g=np.polyfit([0,700,1121,1380],[66,312,449,517],2); xs=np.arange(0,1386); band=np.stack([hp[np.clip((np.polyval(g,xs)+o).round().astype(int),0,1079),xs] for o in range(-24,25)])
    cv2.imwrite("%s/band.png"%__import__("sys").argv[1],np.clip(cv2.resize(band,(1386,49*6),interpolation=cv2.INTER_NEAREST)*3+60,0,255).astype(np.uint8))
    for a in range(0,1386,154):
        v=np.maximum(band[:,a:a+154],0).mean(1); pk=[o for o in range(1,48) if v[o]>v[o-1] and v[o]>=v[o+1] and v[o]>1.0]; print(a,"peaks",[(o-24,round(float(v[o]),1)) for o in pk])
    g2=np.polyfit([1391,1476.6,1577,1640],[518,559,600,618.6],2); xs=np.arange(1391,1705); band=np.stack([hp[np.clip((np.polyval(g2,xs)+o).round().astype(int),0,1079),xs] for o in range(-14,15)])
    for a in range(0,314,60):
        v=np.maximum(band[:,a:a+60],0).mean(1); pk=[o for o in range(1,28) if v[o]>v[o-1] and v[o]>=v[o+1] and v[o]>1.0]; print("right",1391+a,"peaks",[(o-14,round(float(v[o]),1)) for o in pk])
    print(json.dumps(res)); print("guess",g.tolist(),g2.tolist())
