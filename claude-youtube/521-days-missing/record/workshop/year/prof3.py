import sys,time; sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/gfx3')
import numpy as np, gl, shots_year as Y
g=gl.GL(1920,1080); f=Y.make("v2-04-03",g,124/24); T=f.Y.T; t=3.0; f(t,1)
def run():
    a=time.process_time(); b=time.time(); h=f(t,2)["hdr"]; return (time.process_time()-a)/2,(time.time()-b)/2,h
def rep(l,ref=None):
    r=run(); print(f"{l:34s} cpu {r[0]:.2f} wall {r[1]:.2f}"+("" if ref is None else f"  mean change {np.abs(r[2]-ref).mean():.4f} max {np.abs(r[2]-ref).max():.2f}"),flush=True); return r[2]
a=rep("as is"); a=rep("as is"); T["noiseT"].anisotropy=1.; rep("noise 1",a); T["motT"].anisotropy=2.; rep("+ drawings 2",a); T["numT"].anisotropy=4.; rep("+ numerals 4",a)
