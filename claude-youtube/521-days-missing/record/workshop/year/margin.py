import sys; sys.path.insert(0,'$WORK/year/work/gfx3')
import numpy as np, gl, shots_year as Y, json
sh=sys.argv[1]; g=gl.GL(320,180); n={s["id"]:s["frames"] for s in json.load(open('$WORK/year/work/design/edit/EDL_v2.json'))["shots"]}[sh]
f=Y.make(sh,g,n/24)
for t in map(float,sys.argv[2].split(",")):
    f(t if t>=0 else (n-1)/24,1)
    for w,q in f.Y.seen:
        q=np.array(q)*.5+.5; print(f"{t:5.2f} {w:14s} left {q[:,0].min()*100:5.1f}%  right {(1-q[:,0].max())*100:5.1f}%  bottom {q[:,1].min()*100:5.1f}%  top {(1-q[:,1].max())*100:5.1f}%  height {(q[:,1].max()-q[:,1].min())*100:4.1f}%")
