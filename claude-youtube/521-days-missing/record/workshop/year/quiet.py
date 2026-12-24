# quiet.py: last frames of the three holds with the quiet zone off / on, and what the zone takes away
import sys,os; W='$WORK/year/work'; sys.path.insert(0,W+'/gfx3'); os.chdir(W)
try: open("/proc/self/autogroup","w").write("3")
except OSError: pass
import numpy as np, gl, shots_year as Y, json, cv2
n={s["id"]:s["frames"] for s in json.load(open('design/edit/EDL_v2.json'))["shots"]}; g=gl.GL(960,540); out=[]
for s,back in (("v2-08-05",3),("v2-04-04",3),("v2-04-01",3)):
    f=Y.make(s,g,n[s]/24); t=(n[s]-back)/24; D=f.Y.draw; im=[]
    for on in (0,1):
        f.Y.draw=(lambda *a,**k: D(*a,**{**k,"quiet":0.0})) if not on else D
        r=f(t,4); x=gl.finish(r["hdr"],7,**r.get("finish",{})); x=np.asarray(x); x=x[...,:3]; x=(x*255).clip(0,255).astype(np.uint8) if x.dtype!=np.uint8 else x; im.append(x[...,::-1].copy())
    d=np.abs(im[0].astype(int)-im[1]).max(-1); print(s,"t %.2f"%t,"pixels changed by the zone: %.2f %%, strongest change %d"%((d>8).mean()*100,d.max()),flush=True); out.append(np.hstack([im[1],cv2.cvtColor((d*4).clip(0,255).astype(np.uint8),cv2.COLOR_GRAY2BGR)]))
cv2.imwrite('$WORK/year/quiet.png',np.vstack(out))
