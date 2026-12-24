import sys,time; sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/gfx3')
import numpy as np, gl, shots_year as Y, moderngl
g=gl.GL(960,540); f=Y.make("v2-04-03",g,124/24); t=float(sys.argv[1]); f(t,1); v=f.Y.v
def run(n=4):
    a=time.time(); f(t,n if n<4 else n); return time.time()-a
class Off:
    def __init__(s,o): s.o=o
    def render(s,*a,**k): pass
def T(lbl,names):
    o={n:v[n] for n in names}
    for n in names: v[n]=Off(o[n])
    b=min(run(2) for _ in range(1))/2; v.update(o); print(f"{lbl:22s} {b:.2f} s per moment without it",flush=True)
print(f"all {min(run(2) for _ in range(1))/2:.2f}",flush=True)
T("shadow",["tshad","bshad","rshad"]); T("tiles",["tile"]); T("bed+rail",["bed","rail"]); T("sky",["sky"]); T("water",["water"]); T("snow/leaves",["leaf","soft"])
