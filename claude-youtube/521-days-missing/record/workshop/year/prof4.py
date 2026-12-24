import sys,time; sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/gfx3')
import numpy as np, gl, shots_year as Y
g=gl.GL(1920,1080); f=Y.make("v2-04-03",g,124/24); f(3.,1)
for t in (.3,3.,3.): a=time.process_time(); b=time.time(); f(t,2); print(f"t {t}: cpu {(time.process_time()-a)/2:.2f} wall {(time.time()-b)/2:.2f} per moment",flush=True)
