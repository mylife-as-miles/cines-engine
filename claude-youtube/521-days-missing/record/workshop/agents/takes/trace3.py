import sys,json,cv2,numpy as np,importlib.util as iu
s=iu.spec_from_file_location("tr",sys.argv[1]+"/trace.py"); tr=iu.module_from_spec(s); s.loader.exec_module(tr); im,hp=tr.im,tr.hp
g=np.poly1d([-3.943102136294848e-05,0.38289760799584666,65.57725811832414]); X=[77,231,385,539,693,847,1001,1155,1309]
off={"b_top":[-10,-11,-12,-11,-10,-7,-4,-3,-3],"b_mid":[-7,-7.5,-7,-6,-4,-2,0,1,1],"b_low":[-4,-4,-4,-2,0,3,5,6,4]}
def ref(c0,xs,win=1.9,deg=4):                                           # starts from a good curve and stays within `win` of it
    c=c0
    for k in range(5):
        P,Y,W=[],[],[]
        for x in xs:
            yy=np.polyval(c,x); a,b=int(np.ceil(yy-win)),int(np.floor(yy+win))+1
            if a<0 or b>1079: continue
            v=np.maximum(hp[a:b,x],0)**2; q=v.sum()
            if q>9: P.append(x); Y.append((v*np.arange(a,b)).sum()/q); W.append(min(q,2000)**.5)
        c=np.polyfit(P,Y,deg,w=W)
    return c,len(P),float(np.median(np.abs(np.array(Y)-np.polyval(c,P))))
out={}
for n,o in off.items():
    c0=np.polyfit(X,[g(x)+q for x,q in zip(X,o)],4); c,m,e=ref(c0,range(0,1384)); out[n]=(c.tolist(),0,1383); print(n,m,"%.2f"%e,[round(float(np.polyval(c,x)-g(x)),1) for x in X])
c,xs,m,e=tr.fit([(120,33),(700,262.7),(784,296),(1121,413),(1286.7,462.7),(1392,489)],6); out["up_left"]=(c.tolist(),30,1393); print("up_left","%.2f"%e)
c,xs,m,e=tr.fit([(908,667),(1080,632),(1219,600),(1385,546)],6); out["drop"]=(c.tolist(),908,1388); print("drop","%.2f"%e)
# to the right of the pole: look at it in a straightened, enlarged band first
def draw(names,box,k,f,gain=1.6):
    x0,y0,x1,y1=box; v=np.clip(cv2.resize(im[y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)*gain,0,255).astype(np.uint8)
    for n in names:
        c,a,b=out[n]; p=[((x-x0+.5)*k,(np.polyval(c,x)-y0+.5)*k) for x in np.arange(max(a,x0),min(b,x1)+1)]
        if len(p)>1: cv2.polylines(v,[np.int32(p)],False,(0,0,255),1,cv2.LINE_AA)
    cv2.imwrite(f,v)
draw(["b_top","b_mid","b_low","up_left"],(0,0,480,330),3,sys.argv[1]+"/o08.png"); draw(["b_top","b_mid","b_low","up_left","drop"],(1000,380,1420,560),3,sys.argv[1]+"/o09.png"); draw([],(1380,470,1920,720),3,sys.argv[1]+"/o10.png",1.7)
json.dump(out,open(sys.argv[1]+"/wires.json","w"))
