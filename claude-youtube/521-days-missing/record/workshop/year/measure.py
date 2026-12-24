# measure.py SHOT [file]: frames, brightness, and how sharp the words are, from the finished video
import sys; sys.path.insert(0,'$WORK/year/work/gfx3')
import numpy as np, cv2, json, gl, shots_year as Y
R='/home/user/cines-engine/claude-youtube/521-days-missing/'; s=sys.argv[1]; path=sys.argv[2] if len(sys.argv)>2 else R+f'out/gfx3/{s}.mp4'
want={x["id"]:x["frames"] for x in json.load(open(R+'design/edit/EDL_v2.json'))["shots"]}[s]
HOLD={"v2-04-03":[("DECEMBER 2025",2.6),("DECEMBER 2025",-1)],"v2-08-05":[("521",3.5),("521",-1)],"v2-04-04":[("MAY 2026",1.3),("MAY 2026",-1),("MAY 2025",1.3),("MAY 2025",-1)],"v2-04-01":[("AUGUST 2025",1.0),("AUGUST 2025",-1)]}[s]
need={(round(t*24) if t>=0 else want-1) for _,t in HOLD}; c=cv2.VideoCapture(path); fps=c.get(cv2.CAP_PROP_FPS); lum=[]; burnt=[]; black=[]; keep={}; n=0; prev=None; still=0
while True:
    ok,f=c.read()
    if not ok: break
    y=f@np.array([.0722,.7152,.2126]); lum.append(y.mean()); burnt.append((f.min(-1)>=250).mean()*100); black.append((f.max(-1)<=4).mean()*100)
    if n in need: keep[n]=f.copy()
    small=cv2.resize(f,(160,90),interpolation=cv2.INTER_AREA).astype(int)
    if prev is not None and np.abs(small-prev).mean()<.02: still+=1
    prev=small; n+=1
h,w=f.shape[:2] if f is not None else next(iter(keep.values())).shape[:2]
print(f"{s}: {n} of {want} frames, {w}x{h}, {fps:g} fps | brightness {np.mean(lum):.0f} of 255 on average, darkest frame {min(lum):.0f} (no. {int(np.argmin(lum))}), brightest {max(lum):.0f} (no. {int(np.argmax(lum))}) | burnt out at most {max(burnt):.2f} %, pure black at most {max(black):.2f} % | repeated frames {still}")
g=gl.GL(320,180); fn=Y.make(s,g,want/24); lin=lambda v: np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
for word,t in HOLD:
    k=round(t*24) if t>=0 else want-1; fn(k/24,1); q=np.array(dict(fn.Y.seen)[word]); P=np.c_[(q[:,0]*.5+.5)*w,(1-(q[:,1]*.5+.5))*h][[0,1,3,2]]
    m=np.zeros((h,w),np.uint8); cv2.fillConvexPoly(m,P.round().astype(np.int32),1); f=keep[k]; y=(f@np.array([.0722,.7152,.2126])).astype(float); L=lin(f[...,::-1]/255.)@np.array([.2126,.7152,.0722])
    v=y[m>0]; th,_=cv2.threshold(v.astype(np.uint8).reshape(-1,1),0,255,cv2.THRESH_OTSU); hi,lo=np.median(v[v>th]),np.median(v[v<=th]); ratio=(np.median(L[(m>0)&(y>th)])+.05)/(np.median(L[(m>0)&(y<=th)])+.05); W=[]
    y0,y1=int(P[:,1].min()),int(np.ceil(P[:,1].max()))
    for r in range(max(0,y0),min(h,y1)):
        xs=np.flatnonzero(m[r]); 
        if len(xs)<8: continue
        a=y[r,xs[0]:xs[-1]+1]; d=np.sign(np.diff(a)); i=0
        while i<len(d):
            j=i
            while j+1<len(d) and d[j+1]==d[i]: j+=1
            p=a[i:j+2]; D=p[-1]-p[0]
            if abs(D)>.7*(hi-lo) and d[i]!=0:
                u=(p-p[0])/D; x=np.arange(len(p)); W.append(np.interp(.9,u,x)-np.interp(.1,u,x))
            i=j+1
    print(f"   {word} at {k/24:.2f} s: edges {np.median(W):.1f} px wide (10 to 90 %, {len(W)} edges measured), letters {ratio:.1f} times brighter than what is behind them, word {100*(P[:,0].max()-P[:,0].min())/w:.0f} % of the width")
