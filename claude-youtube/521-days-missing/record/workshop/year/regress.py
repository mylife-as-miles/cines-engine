import sys; sys.path.insert(0,'$WORK/year/work/gfx3')
import numpy as np, cv2, gl, inspect, shots_year as Y
S='$WORK/year/'
g=gl.GL(640,360); f=Y.make("v2-04-03",g,124/24); c=cv2.VideoCapture(S+'p_v2-04-03.mp4'); old=[]
while True:
    ok,x=c.read()
    if not ok: break
    old.append(x)
print(len(old),"old frames"); rows=[]
for n in (2,14,23,28,60,118):
    r=f(n/24,3); im=gl.finish(r["hdr"],n,**r.get("finish",{}))
    im=cv2.cvtColor(np.asarray(im)[...,:3].astype(np.uint8),cv2.COLOR_RGB2BGR); a=cv2.GaussianBlur(im,(0,0),1.5).astype(int); b=cv2.GaussianBlur(old[n],(0,0),1.5).astype(int); d=np.abs(a-b)
    print("frame",n,"mean difference %.2f  worst %.0f  of 255; mean level now %s then %s"%(d.mean(),np.percentile(d,99.9),a.mean((0,1)).round(1),b.mean((0,1)).round(1)),flush=True); rows.append(np.hstack([old[n],im]))
cv2.imwrite(S+'regress.png',np.vstack(rows))
