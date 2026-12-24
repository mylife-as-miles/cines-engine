import sys,time,resource; sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/gfx3')
import numpy as np, cv2, gl, shots_year as Y
S='$WORK/year/'; N=int(sys.argv[1]); i=int(sys.argv[2])
Y.moments=lambda sub,n: N                                   # only here, in the test: the project's file stays as it is
g=gl.GL(1920,1080); f=Y.make("v2-04-04",g,49/24); c0=resource.getrusage(resource.RUSAGE_SELF); t0=time.time()
r=f(i/24,4); im=np.asarray(gl.finish(r["hdr"],i,**r.get("finish",{})))[...,:3].astype(np.uint8); c1=resource.getrusage(resource.RUSAGE_SELF)
cv2.imwrite(S+f'ribs_{N}_{i}.png',cv2.cvtColor(im,cv2.COLOR_RGB2BGR)); print(f"frame {i} with {N} moments: {time.time()-t0:.0f} s, {c1.ru_utime+c1.ru_stime-c0.ru_utime-c0.ru_stime:.0f} CPU seconds")
