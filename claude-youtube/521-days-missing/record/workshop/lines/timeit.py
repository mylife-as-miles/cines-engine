import sys,time,resource
sys.path.insert(0,"gfx3")
from gl import GL
import shots_lines as L, cv2
shot,dur=sys.argv[1],float(sys.argv[2]); g=GL(1920,1080); f=L.make(shot,g,dur); f(.5,1)
for t in map(float,sys.argv[3].split(",")):
    u=lambda:(lambda r:r.ru_utime+r.ru_stime)(resource.getrusage(resource.RUSAGE_SELF)); a,b=time.time(),u(); f(t,6); print(shot,t,"wall %.1f cpu %.1f"%(time.time()-a,u()-b),flush=True)
