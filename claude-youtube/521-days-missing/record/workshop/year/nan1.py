import sys; sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/gfx3')
import numpy as np, gl, shots_year as Y
g=gl.GL(960,540); f=Y.make("v2-04-03",g,124/24)
for n in (0,1,2,3):
    a=f(n/24,6)["hdr"]; m=~np.isfinite(a).all(-1); print(n,int(m.sum()),np.argwhere(m)[:3].tolist(),flush=True)
